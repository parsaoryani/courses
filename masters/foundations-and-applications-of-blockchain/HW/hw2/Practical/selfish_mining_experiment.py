"""
Selfish Mining Attack Experiment Runner.

Evaluates the impact of the difficulty adjustment window (R) on the success
of a Selfish Mining attack (Eyal & Sirer strategy) across 7 metrics.
"""
from __future__ import annotations

import statistics
from dataclasses import asdict, dataclass, fields
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

from selfish_mining_simulator import SelfishMiningSimulator, SelfishMiningOutcome

# Metrics that are averaged across replicate seeds; a "_std" column is added
# for each of these to report run-to-run variability.
_REPLICATED_METRIC_FIELDS = [
    "avg_block_generation_time",
    "attacker_block_share",
    "attacker_relative_revenue",
    "chain_quality",
    "num_forks",
    "num_discarded_blocks",
    "network_waste_rate",
    "total_blocks_mined",
    "total_honest_blocks_mined",
    "total_attacker_blocks_mined",
    "main_chain_blocks",
    "simulation_time",
]


@dataclass
class SelfishMiningMetrics:
    """Container for the metrics of a single simulation run (or, once averaged
    by run_all_selfish_mining_experiments, the mean over several replicate
    seeds for one R value)."""
    R: int                                    # Difficulty adjustment window
    alpha: float                              # Attacker's hashing power
    gamma: float                              # Propagation parameter
    avg_block_generation_time: float          # Metric 1
    attacker_block_share: float               # Metric 2
    attacker_relative_revenue: float          # Metric 3
    chain_quality: float                      # Metric 4
    num_forks: float                          # Metric 5
    num_discarded_blocks: float               # Metric 6
    network_waste_rate: float                 # Metric 7
    total_blocks_mined: float
    total_honest_blocks_mined: float
    total_attacker_blocks_mined: float
    main_chain_blocks: float
    simulation_time: float
    num_runs: int = 1                         # Replicate seeds averaged into this row
    attacker_relative_revenue_std: float = 0.0
    network_waste_rate_std: float = 0.0


def calculate_metrics_from_outcome(outcome: SelfishMiningOutcome) -> SelfishMiningMetrics:
    main_chain_blocks = outcome.confirmed_height
    timestamps = outcome.confirmed_timestamps

    # Metric 1: Average block generation time (mean inter-block interval on the main chain)
    avg_block_time = 0.0
    if len(timestamps) >= 2:
        avg_block_time = (timestamps[-1] - timestamps[0]) / (len(timestamps) - 1)

    # Metric 2: Attacker's share of blocks in the main chain
    attacker_share = outcome.attacker_accepted / main_chain_blocks if main_chain_blocks > 0 else 0.0

    # Metric 3: Attacker's relative revenue (accepted attacker blocks / total main chain blocks)
    attacker_revenue = attacker_share

    # Metric 4: Chain Quality - min fraction of honest blocks over sliding 100-block windows
    miners = outcome.confirmed_miners
    if len(miners) >= 100:
        window = 100
        min_quality = 1.0
        for i in range(len(miners) - window + 1):
            seg = miners[i:i + window]
            honest_in_seg = sum(1 for m in seg if m != "attacker")
            min_quality = min(min_quality, honest_in_seg / window)
        chain_quality = min_quality
    else:
        chain_quality = 1.0 - attacker_share

    # Metric 5: Number of forks created
    num_forks = outcome.num_forks

    # Metric 6: Number of discarded (stale/orphan) blocks
    num_discarded = outcome.attacker_discarded + outcome.honest_discarded

    # Metric 7: Network hashing-power waste rate
    total_mined = outcome.attacker_mined + outcome.honest_mined
    waste_rate = num_discarded / total_mined if total_mined > 0 else 0.0

    return SelfishMiningMetrics(
        R=outcome.R,
        alpha=outcome.alpha,
        gamma=outcome.gamma,
        avg_block_generation_time=avg_block_time,
        attacker_block_share=attacker_share,
        attacker_relative_revenue=attacker_revenue,
        chain_quality=chain_quality,
        num_forks=num_forks,
        num_discarded_blocks=num_discarded,
        network_waste_rate=waste_rate,
        total_blocks_mined=total_mined,
        total_honest_blocks_mined=outcome.honest_mined,
        total_attacker_blocks_mined=outcome.attacker_mined,
        main_chain_blocks=main_chain_blocks,
        simulation_time=outcome.total_time,
    )


def run_selfish_mining_simulation(
    R: int,
    attacker_power: float = 0.35,
    gamma: float = 0.0,
    target_main_chain_height: int = 500,
    seed: int = 42,
) -> SelfishMiningMetrics:
    """Run a single Selfish Mining simulation with a specific R value."""
    simulator = SelfishMiningSimulator(
        alpha=attacker_power,
        R=R,
        gamma=gamma,
        seed=seed,
    )
    outcome = simulator.run(target_height=target_main_chain_height)
    return calculate_metrics_from_outcome(outcome)


def run_replicated_simulation(
    R: int,
    attacker_power: float = 0.35,
    gamma: float = 0.0,
    target_main_chain_height: int = 500,
    base_seed: int = 42,
    num_runs: int = 20,
) -> SelfishMiningMetrics:
    """
    Run several independent replicate simulations for one R value (each with
    a different seed derived from base_seed) and average the metrics.

    A single stochastic run is noisy: which side wins any given block race,
    and therefore every downstream metric, is a random draw. Averaging over
    many independent seeds is what lets us tell a genuine R-driven effect
    apart from the luck of one particular random seed.
    """
    runs = [
        run_selfish_mining_simulation(
            R=R,
            attacker_power=attacker_power,
            gamma=gamma,
            target_main_chain_height=target_main_chain_height,
            seed=base_seed + i,
        )
        for i in range(num_runs)
    ]

    def mean_of(field_name: str) -> float:
        return statistics.mean(getattr(r, field_name) for r in runs)

    def std_of(field_name: str) -> float:
        return statistics.pstdev(getattr(r, field_name) for r in runs) if len(runs) > 1 else 0.0

    averaged = {name: mean_of(name) for name in _REPLICATED_METRIC_FIELDS}

    return SelfishMiningMetrics(
        R=R,
        alpha=attacker_power,
        gamma=gamma,
        num_runs=num_runs,
        attacker_relative_revenue_std=std_of("attacker_relative_revenue"),
        network_waste_rate_std=std_of("network_waste_rate"),
        **averaged,
    )


def run_all_selfish_mining_experiments(
    output_dir: Path,
    R_values: list[int] | None = None,
    attacker_power: float = 0.35,
    gamma: float = 0.0,
    target_main_chain_height: int = 500,
    seed: int = 42,
    num_runs: int = 20,
) -> list[SelfishMiningMetrics]:
    """
    Run Selfish Mining simulations for all specified R values. Each R value
    is evaluated over `num_runs` independent replicate seeds and averaged,
    to distinguish genuine R-driven effects from single-seed noise.
    """
    if R_values is None:
        R_values = [3, 6, 12, 24, 48]

    output_dir.mkdir(parents=True, exist_ok=True)

    results = []
    for R in R_values:
        print(f"Running {num_runs} replicate simulations for R={R}...")
        metrics = run_replicated_simulation(
            R=R,
            attacker_power=attacker_power,
            gamma=gamma,
            target_main_chain_height=target_main_chain_height,
            base_seed=seed,
            num_runs=num_runs,
        )
        results.append(metrics)
        print(
            f"  R={R}: Attacker revenue={metrics.attacker_relative_revenue:.4f} "
            f"(+/-{metrics.attacker_relative_revenue_std:.4f}), "
            f"Waste rate={metrics.network_waste_rate:.4f}, Forks={metrics.num_forks:.1f}"
        )

    return results


def results_to_dataframe(results: list[SelfishMiningMetrics]) -> pd.DataFrame:
    """Build a tidy Pandas DataFrame (one row per R value) from the metrics."""
    df = pd.DataFrame([asdict(r) for r in results])
    return df.sort_values("R").reset_index(drop=True)


def save_results_to_csv(results: list[SelfishMiningMetrics], output_path: Path) -> None:
    """Save metrics to a clean results.csv via Pandas."""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df = results_to_dataframe(results)
    df.to_csv(output_path, index=False)


def generate_plots(results: list[SelfishMiningMetrics], output_dir: Path) -> None:
    """Generate professional visualizations comparing metrics across R values."""
    output_dir.mkdir(parents=True, exist_ok=True)

    R_values = [r.R for r in results]

    avg_block_times = [r.avg_block_generation_time for r in results]
    attacker_shares = [r.attacker_block_share for r in results]
    revenues = [r.attacker_relative_revenue for r in results]
    chain_qualities = [r.chain_quality for r in results]
    forks = [r.num_forks for r in results]
    discarded = [r.num_discarded_blocks for r in results]
    waste_rates = [r.network_waste_rate for r in results]

    plt.rcParams.update({
        "font.size": 11,
        "axes.edgecolor": "#444444",
        "axes.labelcolor": "#222222",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })

    ACCENT = "#2563eb"

    revenue_err = [r.attacker_relative_revenue_std for r in results]
    waste_err = [r.network_waste_rate_std for r in results]
    n_runs = results[0].num_runs if results else 1

    plots = [
        (revenues, "Attacker Relative Revenue vs. Difficulty Adjustment Period",
         "Relative Revenue (Fraction of Main Chain Blocks)", "attacker_revenue.png", revenue_err),
        (waste_rates, "Network Hashing Power Waste Rate vs. Difficulty Adjustment Period",
         "Waste Rate", "waste_rate.png", waste_err),
        (chain_qualities, "Chain Quality vs. Difficulty Adjustment Period",
         "Chain Quality", "chain_quality.png", None),
        (attacker_shares, "Attacker Block Share vs. Difficulty Adjustment Period",
         "Block Share", "attacker_share.png", None),
        (forks, "Number of Forks vs. Difficulty Adjustment Period",
         "Number of Forks", "num_forks.png", None),
        (discarded, "Discarded (Orphan) Blocks vs. Difficulty Adjustment Period",
         "Number of Discarded Blocks", "num_discarded.png", None),
        (avg_block_times, "Average Block Generation Time vs. Difficulty Adjustment Period",
         "Average Block Time (seconds)", "avg_block_time.png", None),
    ]

    for data, title, ylabel, filename, err in plots:
        fig, ax = plt.subplots(figsize=(9, 5.5))
        if err is not None:
            ax.errorbar(
                R_values, data, yerr=err, marker="o", linewidth=2.2, markersize=8,
                color=ACCENT, capsize=4, ecolor="#94a3b8", elinewidth=1.3,
            )
        else:
            ax.plot(R_values, data, marker="o", linewidth=2.2, markersize=8, color=ACCENT)
        ax.set_title(title, fontsize=13, fontweight="bold")
        ax.set_xlabel("Difficulty Adjustment Window (R, blocks)", fontsize=11)
        ax.set_ylabel(ylabel, fontsize=11)
        ax.grid(True, alpha=0.3)
        ax.set_xticks(R_values)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        fig.text(
            0.99, 0.01, f"mean of {n_runs} replicate seeds; error bars = ±1 std dev",
            ha="right", va="bottom", fontsize=8, color="#666666", style="italic",
        )
        fig.tight_layout(rect=(0, 0.02, 1, 1))
        fig.savefig(output_dir / filename, dpi=160)
        plt.close(fig)

    fig, axes = plt.subplots(2, 4, figsize=(20, 9))
    fig.suptitle(
        "Selfish Mining Attack Analysis: Impact of Difficulty Adjustment Period (R)",
        fontsize=16, fontweight="bold",
    )

    panels = [
        (revenues, "Attacker Revenue", "Revenue", "#dc2626"),
        (waste_rates, "Network Waste Rate", "Waste Rate", "#ea580c"),
        (chain_qualities, "Chain Quality", "Quality", "#16a34a"),
        (attacker_shares, "Attacker Block Share", "Share", "#7c3aed"),
        (forks, "Number of Forks", "Forks", "#78350f"),
        (discarded, "Discarded Blocks", "Count", "#2563eb"),
        (avg_block_times, "Avg Block Time", "Seconds", "#0891b2"),
    ]

    flat_axes = axes.flat
    for ax, (data, title, ylabel, color) in zip(flat_axes, panels):
        ax.plot(R_values, data, marker="o", linewidth=2, color=color)
        ax.set_title(title, fontsize=12, fontweight="bold")
        ax.set_ylabel(ylabel)
        ax.set_xlabel("R (blocks)")
        ax.set_xticks(R_values)
        ax.grid(True, alpha=0.3)

    # Hide the unused 8th subplot
    for ax in list(flat_axes):
        ax.axis("off")

    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(output_dir / "composite_analysis.png", dpi=150)
    plt.close(fig)
