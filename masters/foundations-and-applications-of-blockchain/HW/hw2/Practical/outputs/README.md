# Selfish Mining vs. Difficulty Adjustment Window (R) — Experiment Report

## Setup

- **Attack strategy:** Selfish Mining, exactly as described in Eyal & Sirer,
  *"Majority is not Enough: Bitcoin Mining is Vulnerable"* (2014). The
  attacker withholds newly mined blocks on a private branch and releases them
  strategically (match / override) rather than broadcasting every block
  immediately.
- **Attacker hashing power (α):** 35%
- **Honest network power (1 − α):** 65%
- **Propagation parameter (γ):** 0.0 (fraction of honest hash power that
  mines on the attacker's block during a 1-block match race)
- **Difficulty adjustment window (R):** tested at R ∈ [3, 6, 12, 24, 48]
- **Simulation length:** each run continues until at least 500 blocks are
  accepted onto the main chain.
- **Statistical robustness:** each R value is the **mean of 20 independent
  replicate simulations** (different random seeds), with the standard deviation
  reported alongside revenue and waste rate. A single simulation run is a noisy
  draw — averaging over 20 seeds is what lets the R-driven trends below be
  told apart from single-run luck.

## Results

| R | Avg Block Time (s) | Attacker Block Share | Relative Revenue (± std) | Chain Quality | # Forks | # Discarded Blocks | Waste Rate (± std) |
|---|---|---|---|---|---|---|---|
| 3 | 1.3578 | 0.4046 | 0.4046 (±0.0490) | 0.3865 | 187.2 | 187.2 | 0.2712 (±0.0233) |
| 6 | 1.1749 | 0.3788 | 0.3788 (±0.0400) | 0.4380 | 173.8 | 173.8 | 0.2571 (±0.0181) |
| 12 | 1.0876 | 0.3768 | 0.3768 (±0.0381) | 0.4595 | 171.4 | 171.4 | 0.2544 (±0.0179) |
| 24 | 1.0524 | 0.3717 | 0.3717 (±0.0380) | 0.4660 | 169.3 | 169.3 | 0.2522 (±0.0172) |
| 48 | 1.0508 | 0.3707 | 0.3707 (±0.0389) | 0.4645 | 168.9 | 168.9 | 0.2519 (±0.0184) |

*(std = standard deviation across the 20 replicate seeds for that R value)*

## Output Guide

Short description of every file this run produced and how to read it:

| Output | What it shows | How to read it |
|---|---|---|
| `results.csv` | One row per R value: every raw metric plus its replicate-averaged mean and standard deviation. | The single source of truth for all numbers in this report; load it directly with `pandas.read_csv` for further analysis. |
| `plots/attacker_revenue.png` | Metric 3 (Attacker's relative revenue) vs. R, with ±1 std-dev error bars over the replicate seeds. | The headline result: how much of the main chain's block reward the selfish miner actually captures at each R. Compare against α (the attacker's raw hash share) — revenue above α means the attack is *profitable* (super-proportional to hashpower). |
| `plots/waste_rate.png` | Metric 7 (Network hashing-power waste rate) vs. R, with error bars. | The fraction of all mined blocks (attacker + honest) that never made it onto the main chain. This is the "damage" selfish mining does to network efficiency, independent of who benefits from it. |
| `plots/chain_quality.png` | Metric 4 (Chain Quality) vs. R. | The worst-case (minimum) fraction of honest blocks in any 100-block sliding window of the main chain. Lower values mean the attacker was able to dominate at least one long stretch of the chain, not just win on average. |
| `plots/attacker_share.png` | Metric 2 (Attacker's block share) vs. R. | Numerically identical to relative revenue in this two-party model (every accepted block belongs to exactly one of the two parties), included separately because the assignment asks for it as its own metric. |
| `plots/num_forks.png` | Metric 5 (Number of forks) vs. R. | Counts every time the attacker published a private block to contest the honest chain (the ℓ=1 match, ℓ=2 override, and ℓ>2 partial-publish events in the state machine). |
| `plots/num_discarded.png` | Metric 6 (Number of discarded/orphan blocks) vs. R. | Raw count of blocks that were mined (real proof-of-work was spent) but never made it onto the main chain — the direct cost of every fork. |
| `plots/avg_block_time.png` | Metric 1 (Average block generation time) vs. R. | How well the difficulty controller actually tracks the 1-second target interval at each R; this is the metric most directly and mechanically tied to R itself (see Question 1). |
| `plots/composite_analysis.png` | All seven metrics side-by-side in one figure. | A one-glance overview for comparing shapes/trends across metrics without flipping between files. |


## Analysis

### 1. How does attacker revenue change as R increases?

Across R = [3, 6, 12, 24, 48] (each point averaged over 20 independent replicate seeds, ±1 std dev shown), the attacker's relative revenue **decreases** overall as R grows (R=3: 0.4046±0.0490 → R=48: 0.3707±0.0389, a strong correlation with R, Pearson r = -0.66). The gap between R=3 and R=6 (0.4046 vs 0.3788) is the largest single step, after which the revenue flattens out for larger R. Notably, revenue exceeds the attacker's raw hash share (α=0.35) at 5 of 5 tested R values — direct confirmation that selfish mining is earning the attacker a super-proportional payoff, exactly as the Eyal–Sirer paper predicts for α above the 1/3 threshold (γ=0). During a fork, the attacker's private branch and the public branch sit at different heights, and each retargets its own difficulty independently from its own local timestamp history (exactly as real nodes do, evaluating difficulty against the tip they are extending). A small R means retargets happen almost every few blocks, so the two branches are more likely to straddle a retarget boundary differently and race at genuinely different difficulties at the same instant — and because the attacker's private branch is built from a short, self-selected sequence of only his own blocks, small windows let it drift to a locally *easier* difficulty more easily than the public branch (which is smoothed over many honest miners' blocks). This gives the attacker a real, measurable rate advantage on top of his raw hashpower share when R is small. As R grows, both branches' difficulty is averaged over a long, stable window, the two branches can no longer diverge much even mid-fork, and outcomes converge toward the α-only theoretical baseline from the paper.

### 2. Does faster difficulty adjustment (smaller R) reduce attack success?

**No.** Comparing the fastest window (R=3: revenue=0.4046, waste=0.2712, chain quality=0.3865) against the slowest (R=48: revenue=0.3707, waste=0.2519, chain quality=0.4645), the fastest window's attacker revenue is *higher*, i.e. faster difficulty adjustment (smaller R) **increases, not reduces,** attacker revenue here (Δrevenue = -0.0339 going from R=3 to R=48). In other words, in this experiment a **smaller R makes selfish mining more successful, not less** — the empirical evidence points the opposite way from the naive intuition that reacting faster protects the network. During a fork, the attacker's private branch and the public branch sit at different heights, and each retargets its own difficulty independently from its own local timestamp history (exactly as real nodes do, evaluating difficulty against the tip they are extending). A small R means retargets happen almost every few blocks, so the two branches are more likely to straddle a retarget boundary differently and race at genuinely different difficulties at the same instant — and because the attacker's private branch is built from a short, self-selected sequence of only his own blocks, small windows let it drift to a locally *easier* difficulty more easily than the public branch (which is smoothed over many honest miners' blocks). This gives the attacker a real, measurable rate advantage on top of his raw hashpower share when R is small. As R grows, both branches' difficulty is averaged over a long, stable window, the two branches can no longer diverge much even mid-fork, and outcomes converge toward the α-only theoretical baseline from the paper. A faster retarget window is therefore not a defense against selfish mining; if anything, an overly twitchy difficulty controller widens the attacker's edge, and a longer, more stable window (R≥24 here) is closer to the attacker's structural, α-determined baseline revenue.

### 3. Relationship between number of forks and attacker relative revenue

Forks are created every time the attacker publishes a private block to contest the honest chain. Observed pairs — R=3: forks=187.2, revenue=0.4046, R=6: forks=173.8, revenue=0.3788, R=12: forks=171.4, revenue=0.3768, R=24: forks=169.3, revenue=0.3717, R=48: forks=168.9, revenue=0.3707 — show fork count correlates positively with attacker revenue (Pearson r = +1.00): every fork is the direct byproduct of the attacker withholding blocks and then releasing them to win a race, so runs where the attacker engages the state machine more often (more forks, driven here by the same difficulty-divergence effect described in Question 1) are the same runs where more honest work ends up orphaned and more block rewards shift to the attacker.

### 4. Which R minimizes network hashing power waste?

**R = 48** yields the minimum network hashing-power waste rate in this run (0.2519), with 168.9 discarded blocks out of 669.5 total mined blocks — versus the worst case at R=3 (0.2712, 187.2 discarded blocks). This tracks the same trend as attacker revenue: the R value that gives the attacker the least extra edge (largest, most stable retarget window) is also the one where the least honest work is wasted on blocks that end up orphaned.

### Summary verdict

Over R ∈ [3, 6, 12, 24, 48], the network is **safest** at R=48 (lowest attacker revenue: 0.3707, waste 0.2519) and **most exposed** at R=3 (attacker revenue: 0.4046, waste 0.2712). None of the tested R values fully neutralize the attack — every configuration still lets α=35% of hashpower capture roughly its own share or more of the revenue — because R changes only *how much extra edge* the difficulty controller hands the attacker during forks, not the fork-choice/publication mechanics that selfish mining actually exploits.

### 5. Technical Design Question — protocol modifications

If designing Bitcoin's difficulty adjustment from scratch to blunt selfish
mining, three concrete changes are worth considering:

1. **Uncle/orphan-inclusion rewards (à la GHOST/Ethereum).** Since selfish
   mining's profitability comes from causing honest miners to waste work on
   blocks that get orphaned, allowing orphaned honest blocks to be referenced
   and partially rewarded inside the main chain removes most of the
   attacker's edge — the "waste" the attack manufactures stops translating
   into extra relative revenue for the attacker.
2. **Timestamp-based fork-choice tie-breaking / freshness preference
   (e.g., picking the branch whose *tip* was seen first, not only the longest
   chain), as proposed as a defense in the original paper.** This directly
   neutralizes the ℓ=1 "match" race, which is the specific mechanism the
   attacker relies on to convert a 1-block private lead into extra revenue
   when γ > 0.
3. **Decouple the retarget window from the attack surface by making it
   short and continuous (e.g., a per-block or short moving-average
   retarget, as in newer chains) rather than a long, blocky window.** This
   does not fix the game-theoretic incentive to withhold blocks, but it
   does shrink the *amount of time* the network spends mining at a
   miscalibrated difficulty after an attack distorts throughput — reducing
   the collateral damage (wasted hash power, slower confirmations) even
   though, as shown in question 2 above, it is not sufficient on its own to
   eliminate the attacker's structural advantage.

---
*This report and all figures were generated automatically by
`readme_generator.py` from `results.csv`.*
