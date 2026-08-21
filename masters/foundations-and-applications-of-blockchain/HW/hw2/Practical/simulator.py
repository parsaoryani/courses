from __future__ import annotations

from dataclasses import dataclass, field
from collections import defaultdict
import heapq
import itertools
import random
from typing import Callable, Optional

from config import MiningConfig
from difficulty import DifficultyController
from hashing import hash_block
from models import Block, BlockHeader, MinerState


@dataclass(order=True)
class Event:
    time: float
    priority: int
    kind: str = field(compare=False)
    miner_id: str = field(compare=False)
    data: dict = field(default_factory=dict, compare=False)


@dataclass(slots=True)
class SimulationOutcome:
    blocks: list[Block]
    main_chain_tip: str
    canonical_chain: list[str]
    orphan_blocks: list[str]
    fork_points: int
    block_timestamps: list[float]
    block_difficulties: list[float]
    miner_stats: dict[str, dict[str, int]]
    main_chain_blocks_by_miner: dict[str, int]
    total_time_to_height: float


class NetworkSimulator:
    def __init__(
        self,
        miners: list[MinerState],
        mining_config: MiningConfig,
        seed: int = 42,
        propagation_delay: float = 0.0,
        pairwise_delay: Optional[dict[tuple[str, str], float]] = None,
    ) -> None:
        self.rng = random.Random(seed)
        self.mining_config = mining_config
        self.delay = float(propagation_delay)
        self.pairwise_delay = pairwise_delay or {}

        self.miners: dict[str, MinerState] = {m.miner_id: m for m in miners}
        self.blocks: dict[str, Block] = {}
        self.children: dict[str, list[str]] = defaultdict(list)
        self.arrival_time: dict[tuple[str, str], float] = {}
        self.event_queue: list[Event] = []
        self.event_counter = itertools.count()

        self.difficulty = DifficultyController(
            initial_difficulty=mining_config.initial_difficulty,
            target_block_interval=mining_config.target_block_interval,
            retarget_window=mining_config.retarget_window,
            min_difficulty=mining_config.min_difficulty,
            max_difficulty=mining_config.max_difficulty,
        )

        self.global_time = 0.0
        self.genesis_work = 0.0
        self.fork_points = 0
        self.tip_height = 0

        self._init_genesis()
        self._schedule_all_active_miners(initial_time=0.0)

    def _init_genesis(self) -> None:
        genesis_header = BlockHeader(
            parent="",
            digest="GENESIS",
            difficulty=self.difficulty.initial_difficulty,
            timestamp=0,
            nonce=0,
        )
        genesis = Block(
            hash="GENESIS",
            header=genesis_header,
            body="GENESIS",
            miner_id="GENESIS",
            height=0,
            chain_work=0.0,
            mined_at=0.0,
        )
        self.blocks["GENESIS"] = genesis
        self.arrival_time[("GENESIS", genesis.hash)] = 0.0

    def _next_nonce(self) -> int:
        return self.rng.randint(0, 2**31 - 1)

    def _sample_mining_time(self, power: float, difficulty: float) -> float:
        rate = max(power / max(difficulty, 1e-12), 1e-12)
        return self.rng.expovariate(rate)

    def _schedule_event(self, time: float, kind: str, miner_id: str, data: Optional[dict] = None) -> None:
        heapq.heappush(
            self.event_queue,
            Event(time=time, priority=next(self.event_counter), kind=kind, miner_id=miner_id, data=data or {}),
        )

    def _get_next_difficulty(self, tip_hash: str) -> float:
        """Calculates the target difficulty for extending a specific chain tip."""
        if tip_hash == "GENESIS":
            return self.difficulty.initial_difficulty
            
        parent = self.blocks[tip_hash]
        chain = self._build_chain(tip_hash)
        timestamps = [self.blocks[h].mined_at for h in chain if h != "GENESIS"]
        
        return self.difficulty.calculate_next_difficulty(
            parent_height=parent.height,
            parent_difficulty=parent.header.difficulty,
            chain_timestamps=timestamps
        )

    def _schedule_mine(self, miner: MinerState, start_time: float) -> None:
        if not miner.active:
            return
            
        current_difficulty = self._get_next_difficulty(miner.tip_hash)
        delay = self._sample_mining_time(miner.power, current_difficulty)
        
        miner.mining_epoch += 1
        self._schedule_event(
            start_time + delay,
            "mine",
            miner.miner_id,
            {"epoch": miner.mining_epoch, "tip_hash": miner.tip_hash},
        )

    def _schedule_all_active_miners(self, initial_time: float) -> None:
        current_best_tip = self._canonical_tip().hash
        for miner in self.miners.values():
            if miner.active:
                miner.tip_hash = current_best_tip
                self._schedule_mine(miner, initial_time)

    def add_miner(self, miner_id: str, power: float, at_time: float) -> None:
        if miner_id in self.miners:
            miner = self.miners[miner_id]
            miner.active = True
            miner.power = power
        else:
            self.miners[miner_id] = MinerState(miner_id=miner_id, power=power, active=True)
            
        miner = self.miners[miner_id]
        
        # اصلاح: ماینر جدید را به بهترین بلاک فعلی متصل می‌کنیم نه بلاک پیدایش
        miner.tip_hash = self._canonical_tip().hash
        
        self._schedule_mine(miner, at_time)

    def remove_miner(self, miner_id: str) -> None:
        miner = self.miners.get(miner_id)
        if miner:
            miner.active = False
            miner.mining_epoch += 1

    def _broadcast_block(self, block: Block) -> None:
        for miner_id, miner in self.miners.items():
            if not miner.active:
                continue
            if miner_id == block.miner_id:
                continue
            delay = self.pairwise_delay.get((block.miner_id, miner_id), self.delay)
            arrival = block.mined_at + delay
            self._schedule_event(arrival, "receive", miner_id, {"block_hash": block.hash})

    def _receive_block(self, miner: MinerState, block_hash: str, receive_time: float) -> None:
        block = self.blocks[block_hash]
        key = (miner.miner_id, block_hash)
        previous = self.arrival_time.get(key)
        if previous is not None and previous <= receive_time:
            return
        self.arrival_time[key] = receive_time

        current_tip = self.blocks[miner.tip_hash]
        candidate = block

        if self._is_better_tip(candidate, current_tip):
            miner.tip_hash = candidate.hash
            miner.mining_epoch += 1
            self._schedule_mine(miner, receive_time)

    def _is_better_tip(self, a: Block, b: Block) -> bool:
        if a.chain_work != b.chain_work:
            return a.chain_work > b.chain_work
        if a.height != b.height:
            return a.height > b.height
        return a.hash < b.hash

    def _canonical_tip(self) -> Block:
        tip = self.blocks["GENESIS"]
        for block in self.blocks.values():
            if self._is_better_tip(block, tip):
                tip = block
        return tip

    def _ancestor_set(self, tip_hash: str) -> set[str]:
        ancestors: set[str] = set()
        current = tip_hash
        while current and current in self.blocks:
            ancestors.add(current)
            current = self.blocks[current].parent
            if current == "":
                break
        ancestors.add("GENESIS")
        return ancestors

    def _mine_block(self, miner: MinerState, event_time: float, tip_hash: str) -> Block:
        parent = self.blocks[tip_hash]
        body = f"coinbase:{miner.miner_id}:{parent.height + 1}"
        timestamp_ms = int(event_time * 1000)
        nonce = self._next_nonce()
        
        target_difficulty = self._get_next_difficulty(tip_hash)
        
        block_hash, digest = hash_block(
            parent_hash=parent.hash,
            body=body,
            difficulty=target_difficulty,
            timestamp_ms=timestamp_ms,
            nonce=nonce,
        )
        header = BlockHeader(
            parent=parent.hash,
            digest=digest,
            difficulty=target_difficulty,
            timestamp=timestamp_ms,
            nonce=nonce,
        )
        block = Block(
            hash=block_hash,
            header=header,
            body=body,
            miner_id=miner.miner_id,
            height=parent.height + 1,
            chain_work=parent.chain_work + target_difficulty,
            mined_at=event_time,
            received_at={miner.miner_id: event_time},
        )
        self.blocks[block.hash] = block
        self.children[parent.hash].append(block.hash)
        miner.blocks_mined += 1
        return block

    def run(
        self,
        target_height: int,
        scheduled_actions: Optional[list[tuple[float, Callable[[], None]]]] = None,
    ) -> SimulationOutcome:
        actions = []
        if scheduled_actions:
            for t, action in scheduled_actions:
                heapq.heappush(actions, (t, next(self.event_counter), action))

        canonical_chain: list[str] = []
        while True:
            next_block_height = self._canonical_tip().height
            if next_block_height >= target_height:
                break

            next_event = self.event_queue[0].time if self.event_queue else float("inf")
            next_action_time = actions[0][0] if actions else float("inf")

            if next_action_time <= next_event:
                t, _, action = heapq.heappop(actions)
                self.global_time = t
                action()
                continue

            event = heapq.heappop(self.event_queue)
            self.global_time = event.time

            miner = self.miners.get(event.miner_id)
            if event.kind == "mine":
                if not miner or not miner.active:
                    continue
                if event.data.get("epoch") != miner.mining_epoch:
                    continue
                if event.data.get("tip_hash") != miner.tip_hash:
                    continue
                block = self._mine_block(miner, event.time, miner.tip_hash)
                miner.tip_hash = block.hash
                miner.mining_epoch += 1
                self._schedule_mine(miner, event.time)
                self._broadcast_block(block)

            elif event.kind == "receive":
                if not miner or not miner.active:
                    continue
                block_hash = event.data["block_hash"]
                if block_hash not in self.blocks:
                    continue
                self._receive_block(miner, block_hash, event.time)

        canonical_tip = self._canonical_tip()
        canonical_chain = self._build_chain(canonical_tip.hash)
        orphan_blocks = [h for h in self.blocks if h not in set(canonical_chain)]
        timestamps = [self.blocks[h].mined_at for h in canonical_chain if h != "GENESIS"]
        difficulties = [self.blocks[h].header.difficulty for h in canonical_chain if h != "GENESIS"]

        miner_stats = {
            miner_id: {
                "blocks_mined": miner.blocks_mined,
                "main_chain_blocks": 0,
                "orphan_blocks": 0,
            }
            for miner_id, miner in self.miners.items()
        }

        canonical_set = set(canonical_chain)
        main_chain_blocks_by_miner: dict[str, int] = defaultdict(int)
        for block_hash in canonical_chain:
            if block_hash == "GENESIS":
                continue
            block = self.blocks[block_hash]
            main_chain_blocks_by_miner[block.miner_id] += 1

        for block_hash, block in self.blocks.items():
            if block_hash == "GENESIS":
                continue
            if block_hash in canonical_set:
                miner_stats[block.miner_id]["main_chain_blocks"] += 1
            else:
                miner_stats[block.miner_id]["orphan_blocks"] += 1

        for miner_id, miner in self.miners.items():
            miner_stats[miner_id]["blocks_mined"] = miner.blocks_mined

        total_time = canonical_tip.mined_at if canonical_tip.hash != "GENESIS" else 0.0

        fork_points = self._count_fork_points(canonical_chain)

        return SimulationOutcome(
            blocks=list(self.blocks.values()),
            main_chain_tip=canonical_tip.hash,
            canonical_chain=canonical_chain,
            orphan_blocks=orphan_blocks,
            fork_points=fork_points,
            block_timestamps=timestamps,
            block_difficulties=difficulties,
            miner_stats=miner_stats,
            main_chain_blocks_by_miner=dict(main_chain_blocks_by_miner),
            total_time_to_height=total_time,
        )

    def _build_chain(self, tip_hash: str) -> list[str]:
        chain: list[str] = []
        current = tip_hash
        while current:
            chain.append(current)
            block = self.blocks[current]
            if block.parent == "":
                break
            current = block.parent
        return list(reversed(chain))

    def _count_fork_points(self, canonical_chain: list[str]) -> int:
        count = 0
        canonical_set = set(canonical_chain)
        for parent, children in self.children.items():
            if parent in canonical_set and len(children) > 1:
                count += 1
        return count
