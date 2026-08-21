"""
Event-driven Selfish Mining engine implementing the exact attack strategy from
Eyal & Sirer, "Majority is not Enough: Bitcoin Mining is Vulnerable" (2014).

Unlike a naive two-miner race (where every miner broadcasts every block the
instant it is found), this engine gives the attacker the core selfish-mining
capability: the ability to withhold newly-found blocks on a private branch
and release them strategically to maximize the honest network's wasted work.

State machine (lead = length of attacker's private branch beyond the last
publicly-confirmed block):

  Attacker finds a block  -> lead += 1, kept private (never published
                              proactively).

  Honest network finds a block (lead == ell *before* this event):
    ell == 0  -> attacker has nothing hidden; honest block confirmed directly.
    ell == 1  -> "match": attacker immediately publishes his one private
                 block, creating a fork of equal length (state 0' in the
                 paper's Markov chain). This does NOT resolve instantly with
                 a single coin flip -- three parties are now racing to mine
                 the *next* block, each potentially at its own branch
                 difficulty:
                   (i)   the attacker keeps mining on his own (now-public)
                         disputed block, at rate alpha;
                   (ii)  a gamma fraction of the honest network also mines on
                         the attacker's disputed block, at rate gamma*(1-alpha);
                   (iii) the remaining (1-gamma) of the honest network mines
                         on its own competing block, at rate (1-gamma)*(1-alpha).
                 Whichever of these three fires next resolves the tie:
                   (i)   attacker wins outright: both the disputed block and
                         the new one are confirmed to the attacker (revenue
                         2), the honest competing block is orphaned.
                   (ii)  the attacker's branch is extended by an honest miner:
                         the disputed block is confirmed to the attacker
                         (revenue 1) and the new block to the honest network
                         (revenue 1); the honest network's original competing
                         block is orphaned.
                   (iii) the honest network extends its own branch: both the
                         original competing block and the new one are
                         confirmed to the honest network (revenue 2); the
                         attacker's disputed block is orphaned entirely.
                 This exactly mirrors the paper's cases (b), (c), (d) for
                 state 0' -- a simplified single coin-flip resolution
                 systematically undercounts the attacker's revenue, because
                 it omits case (i) (attacker wins outright with 2 blocks).
    ell == 2  -> attacker publishes his entire 2-block private branch; it is
                 strictly longer than the honest chain, so both attacker
                 blocks are confirmed and the honest block is orphaned.
    ell  > 2  -> attacker publishes only the next private block in order,
                 just enough to keep his branch strictly longer; that block
                 is confirmed and the honest block is orphaned, lead -= 1.

Why R actually matters here
----------------------------
During a fork, the attacker's private branch and the public branch sit at
*different heights* (public height = confirmed_height, private/attacker
height = confirmed_height + lead). Each branch retargets its own difficulty
independently, purely based on the block-height it has reached modulo R and
the timestamps along *its own* history. Because forks routinely straddle a
retarget boundary for one branch but not the other, the two branches can
race at genuinely different difficulties at the same moment in wall-clock
time. This is the real mechanism (grounded in Bitcoin's per-chain-tip
difficulty rule) through which the retarget window R influences who wins
each block race -- smaller R means more frequent, noisier retargets, so
divergence between the two competing difficulties during an active fork is
more likely and larger in magnitude, directly perturbing the attacker's
effective win probability away from the "ideal" memoryless value of alpha.

Each round draws two independent candidate inter-arrival times -- one for
the attacker's branch (rate = alpha / D_private), one for the honest
network's branch (rate = (1 - alpha) / D_public) -- and whichever fires
first determines the winner and the elapsed wall-clock time, exactly
mirroring two independent competing Poisson mining processes that may run
at different difficulties.
"""
from __future__ import annotations

import random
from dataclasses import dataclass

from difficulty import DifficultyController


@dataclass
class SelfishMiningOutcome:
    R: int
    alpha: float
    gamma: float

    confirmed_height: int
    confirmed_timestamps: list[float]
    confirmed_miners: list[str]          # "attacker" / "honest", aligned with confirmed_timestamps
    confirmed_difficulties: list[float]

    attacker_mined: int
    honest_mined: int
    attacker_accepted: int
    honest_accepted: int
    attacker_discarded: int
    honest_discarded: int
    num_forks: int
    total_time: float


class SelfishMiningSimulator:
    def __init__(
        self,
        alpha: float,
        R: int,
        gamma: float = 0.0,
        target_block_interval: float = 1.0,
        initial_difficulty: float = 1.0,
        min_difficulty: float = 1e-6,
        max_difficulty: float = 1e6,
        seed: int = 42,
    ) -> None:
        if not (0.0 < alpha < 1.0):
            raise ValueError("alpha must be in (0, 1)")
        if not (0.0 <= gamma <= 1.0):
            raise ValueError("gamma must be in [0, 1]")

        self.alpha = alpha
        self.gamma = gamma
        self.rng = random.Random(seed)
        self.difficulty_ctrl = DifficultyController(
            initial_difficulty=initial_difficulty,
            target_block_interval=target_block_interval,
            retarget_window=R,
            min_difficulty=min_difficulty,
            max_difficulty=max_difficulty,
        )
        self.R = R

    def run(self, target_height: int) -> SelfishMiningOutcome:
        rng = self.rng
        alpha = self.alpha
        gamma = self.gamma
        ctrl = self.difficulty_ctrl

        confirmed_height = 0
        confirmed_timestamps: list[float] = []
        confirmed_miners: list[str] = []
        confirmed_difficulties: list[float] = []
        public_tip_difficulty = ctrl.initial_difficulty

        global_time = 0.0
        lead = 0
        # Each private block: (mined_at, difficulty_it_was_mined_at)
        private_blocks: list[tuple[float, float]] = []

        # State 0' (match) bookkeeping: set only while a 1-block tie is being
        # actively raced out (see the module docstring for the three-way race).
        matched = False
        disputed_block: tuple[float, float] | None = None       # attacker's revealed block
        honest_pending_block: tuple[float, float] | None = None  # honest's competing block

        attacker_mined = 0
        honest_mined = 0
        attacker_accepted = 0
        honest_accepted = 0
        attacker_discarded = 0
        honest_discarded = 0
        num_forks = 0

        def confirm(miner: str, timestamp: float, difficulty: float) -> None:
            nonlocal confirmed_height, public_tip_difficulty
            confirmed_height += 1
            confirmed_timestamps.append(timestamp)
            confirmed_miners.append(miner)
            confirmed_difficulties.append(difficulty)
            public_tip_difficulty = difficulty

        while confirmed_height < target_height:
            if matched:
                # Three-way race to resolve state 0' (see docstring): the
                # attacker extending his own disputed block, honest miners
                # (fraction gamma) joining the attacker's block, and the
                # remaining honest miners extending their own block.
                disputed_time, disputed_diff = disputed_block
                honest_time, honest_diff = honest_pending_block

                d_on_attacker_branch = ctrl.calculate_next_difficulty(
                    parent_height=confirmed_height + 1,
                    parent_difficulty=disputed_diff,
                    chain_timestamps=confirmed_timestamps + [disputed_time],
                )
                d_on_honest_branch = ctrl.calculate_next_difficulty(
                    parent_height=confirmed_height + 1,
                    parent_difficulty=honest_diff,
                    chain_timestamps=confirmed_timestamps + [honest_time],
                )

                rate_attacker_continue = max(alpha / max(d_on_attacker_branch, 1e-12), 1e-12)
                rate_honest_on_attacker = max(gamma * (1.0 - alpha) / max(d_on_attacker_branch, 1e-12), 1e-12)
                rate_honest_on_own = max((1.0 - gamma) * (1.0 - alpha) / max(d_on_honest_branch, 1e-12), 1e-12)

                dt_a = rng.expovariate(rate_attacker_continue)
                dt_ga = rng.expovariate(rate_honest_on_attacker) if gamma > 0.0 else float("inf")
                dt_oh = rng.expovariate(rate_honest_on_own) if gamma < 1.0 else float("inf")

                winner = min(("attacker_continue", dt_a), ("honest_on_attacker", dt_ga), ("honest_on_own", dt_oh), key=lambda p: p[1])[0]
                global_time += min(dt_a, dt_ga, dt_oh)

                if winner == "attacker_continue":
                    attacker_mined += 1
                    confirm("attacker", disputed_time, disputed_diff)
                    confirm("attacker", global_time, d_on_attacker_branch)
                    attacker_accepted += 2
                    honest_discarded += 1
                elif winner == "honest_on_attacker":
                    honest_mined += 1
                    confirm("attacker", disputed_time, disputed_diff)
                    confirm("honest", global_time, d_on_attacker_branch)
                    attacker_accepted += 1
                    honest_accepted += 1
                    honest_discarded += 1
                else:  # honest_on_own
                    honest_mined += 1
                    confirm("honest", honest_time, honest_diff)
                    confirm("honest", global_time, d_on_honest_branch)
                    honest_accepted += 2
                    attacker_discarded += 1

                matched = False
                disputed_block = None
                honest_pending_block = None
                lead = 0
                continue

            # Difficulty target for the honest network's next candidate block,
            # based purely on the public/confirmed chain's own history.
            d_pub = ctrl.calculate_next_difficulty(
                parent_height=confirmed_height,
                parent_difficulty=public_tip_difficulty,
                chain_timestamps=confirmed_timestamps,
            )

            # Difficulty target for the attacker's next private block. If the
            # attacker currently has no private lead, he is mining on the
            # public tip, so his difficulty equals the public one. Otherwise
            # it is retargeted from his own private branch's history, which
            # may have crossed a different set of retarget boundaries.
            if lead > 0:
                private_tip_difficulty = private_blocks[-1][1]
                private_timestamps = [t for t, _ in private_blocks]
                d_priv = ctrl.calculate_next_difficulty(
                    parent_height=confirmed_height + lead,
                    parent_difficulty=private_tip_difficulty,
                    chain_timestamps=confirmed_timestamps + private_timestamps,
                )
            else:
                d_priv = d_pub

            rate_honest = max((1.0 - alpha) / max(d_pub, 1e-12), 1e-12)
            rate_attacker = max(alpha / max(d_priv, 1e-12), 1e-12)

            dt_honest = rng.expovariate(rate_honest)
            dt_attacker = rng.expovariate(rate_attacker)

            if dt_attacker < dt_honest:
                # Attacker finds the next block first.
                global_time += dt_attacker
                attacker_mined += 1
                lead += 1
                private_blocks.append((global_time, d_priv))
                continue

            # Honest network finds the next block first.
            global_time += dt_honest
            honest_mined += 1
            ell = lead

            if ell == 0:
                confirm("honest", global_time, d_pub)
                honest_accepted += 1

            elif ell == 1:
                num_forks += 1
                disputed_block = private_blocks.pop(0)
                honest_pending_block = (global_time, d_pub)
                matched = True

            elif ell == 2:
                num_forks += 1
                for t, d in private_blocks:
                    confirm("attacker", t, d)
                    attacker_accepted += 1
                private_blocks = []
                honest_discarded += 1
                lead = 0

            else:  # ell > 2
                num_forks += 1
                t, d = private_blocks.pop(0)
                confirm("attacker", t, d)
                attacker_accepted += 1
                honest_discarded += 1
                lead -= 1

        # Flush any remaining private blocks: the attacker is strictly ahead,
        # so in reality he would publish and win with this remaining branch.
        for t, d in private_blocks:
            confirm("attacker", t, d)
            attacker_accepted += 1

        return SelfishMiningOutcome(
            R=self.R,
            alpha=alpha,
            gamma=gamma,
            confirmed_height=confirmed_height,
            confirmed_timestamps=confirmed_timestamps,
            confirmed_miners=confirmed_miners,
            confirmed_difficulties=confirmed_difficulties,
            attacker_mined=attacker_mined,
            honest_mined=honest_mined,
            attacker_accepted=attacker_accepted,
            honest_accepted=honest_accepted,
            attacker_discarded=attacker_discarded,
            honest_discarded=honest_discarded,
            num_forks=num_forks,
            total_time=global_time,
        )
