from __future__ import annotations

from dataclasses import asdict
from pathlib import Path
import csv
import json
import statistics

import matplotlib.pyplot as plt

from config import SimulationConfig
from models import MinerState
from simulator import NetworkSimulator


def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _write_json(path: Path, payload) -> None:
    with path.open("w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)


def _write_blocks_csv(path: Path, blocks) -> None:
    rows = []
    for block in blocks:
        rows.append(
            {
                "hash": block.hash,
                "parent": block.parent,
                "miner_id": block.miner_id,
                "height": block.height,
                "difficulty": block.header.difficulty,
                "timestamp_s": round(block.mined_at, 6),
                "timestamp_ms": block.header.timestamp,
                "nonce": block.header.nonce,
                "chain_work": round(block.chain_work, 6),
                "body": block.body,
            }
        )
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["hash"])
        writer.writeheader()
        writer.writerows(rows)


def _plot_line(x, y, title, xlabel, ylabel, path: Path) -> None:
    plt.figure(figsize=(10, 5))
    plt.plot(x, y)
    plt.title(title)
    plt.xlabel(xlabel)
    plt.ylabel(ylabel)
    plt.tight_layout()
    plt.savefig(path, dpi=160)
    plt.close()


def run_part_a(output_dir: Path, seed: int, cfg: SimulationConfig) -> dict:
    _ensure_dir(output_dir)
    miners = [MinerState("miner_1", power=1.0)]
    sim = NetworkSimulator(miners, cfg.mining, seed=seed)
    outcome = sim.run(target_height=cfg.part_a.target_height)

    avg_interval = 0.0
    if len(outcome.block_timestamps) >= 2:
        avg_interval = (outcome.block_timestamps[-1] - outcome.block_timestamps[0]) / (len(outcome.block_timestamps) - 1)

    payload = {
        "part": "A",
        "average_block_interval_seconds": avg_interval,
        "final_difficulty": outcome.block_difficulties[-1] if outcome.block_difficulties else cfg.mining.initial_difficulty,
        "block_timestamps_seconds": outcome.block_timestamps,
        "block_difficulties": outcome.block_difficulties,
        "main_chain_tip": outcome.main_chain_tip,
        "canonical_height": len(outcome.canonical_chain) - 1,
    }
    _write_json(output_dir / "summary.json", payload)
    _write_blocks_csv(output_dir / "blocks.csv", outcome.blocks)
    _plot_line(
        list(range(1, len(outcome.block_difficulties) + 1)),
        outcome.block_difficulties,
        "Part A: Difficulty per Main-Chain Block",
        "Main-chain block index",
        "Difficulty",
        output_dir / "difficulty.png",
    )
    return payload


def run_part_b(output_dir: Path, seed: int, cfg: SimulationConfig) -> dict:
    _ensure_dir(output_dir)

    sim = NetworkSimulator(
        [MinerState("miner_1", power=1.0)],
        cfg.mining,
        seed=seed,
    )

    scheduled_actions = []
    miner_powers = {
        "miner_1": 1.0,
        "miner_2": 5.0,
        "miner_3": 10.0,
    }

    def add_miner(miner_id: str, at_time: float) -> None:
        scheduled_actions.append(
            (
                at_time,
                lambda miner_id=miner_id, at_time=at_time:
                sim.add_miner(
                    miner_id,
                    miner_powers[miner_id],
                    at_time,
                ),
            )
        )

    def remove_miner(miner_id: str, at_time: float) -> None:
        scheduled_actions.append(
            (
                at_time,
                lambda miner_id=miner_id:
                sim.remove_miner(miner_id),
            )
        )

    # ---- Scenario ----
    add_miner("miner_2", 5.0)
    add_miner("miner_3", 10.0)

    remove_miner("miner_3", 15.0)
    remove_miner("miner_2", 20.0)

    # ---- Run Simulation ----
    outcome = sim.run(
        target_height=cfg.part_b.target_height,
        scheduled_actions=scheduled_actions,
    )

    # ---- Average Block Interval ----
    avg_interval = 0.0

    if len(outcome.block_timestamps) >= 2:
        avg_interval = (
            outcome.block_timestamps[-1]
            - outcome.block_timestamps[0]
        ) / (len(outcome.block_timestamps) - 1)

    # ---- Block Intervals ----
    block_intervals = []

    if len(outcome.block_timestamps) >= 2:
        block_intervals = [
            outcome.block_timestamps[i]
            - outcome.block_timestamps[i - 1]
            for i in range(1, len(outcome.block_timestamps))
        ]

    # ---- Save Summary ----
    payload = {
        "part": "B",

        "average_block_interval_seconds": avg_interval,

        "final_difficulty": (
            outcome.block_difficulties[-1]
            if outcome.block_difficulties
            else cfg.mining.initial_difficulty
        ),

        "block_timestamps_seconds": outcome.block_timestamps,

        "block_intervals_seconds": block_intervals,

        "block_difficulties": outcome.block_difficulties,

        "miner_activity": {
            miner_id: {
                "blocks_mined": stats["blocks_mined"],
                "main_chain_blocks": stats["main_chain_blocks"],
                "orphan_blocks": stats["orphan_blocks"],
            }
            for miner_id, stats
            in outcome.miner_stats.items()
        },

        "comparison_note":
            "Compared to Part A, this run includes "
            "miner additions/removals every 5 seconds.",
    }

    # ---- Save Files ----
    _write_json(output_dir / "summary.json", payload)

    _write_blocks_csv(
        output_dir / "blocks.csv",
        outcome.blocks,
    )

    # =========================================================
    # Plot 1: Difficulty
    # =========================================================

    _plot_line(
        list(range(1, len(outcome.block_difficulties) + 1)),
        outcome.block_difficulties,

        "Part B: Difficulty per Main-Chain Block",

        "Main-chain block index",
        "Difficulty",

        output_dir / "difficulty.png",
    )
    
    # =========================================================
    # Plot 2: Block Production Time
    # =========================================================

    _plot_line(
        list(range(1, len(block_intervals) + 1)),
        block_intervals,

        "Part B: Block Production Time",

        "Main-chain block index",
        "Block interval (seconds)",

        output_dir / "block_intervals.png",
    )

    return payload



def run_part_c(output_dir: Path, seed: int, cfg: SimulationConfig) -> dict:
    _ensure_dir(output_dir)
    miners = [
        MinerState("fast_miner", power=cfg.part_c.fast_power),
        MinerState("slow_miner", power=cfg.part_c.slow_power),
    ]
    sim = NetworkSimulator(miners, cfg.mining, seed=seed)
    outcome = sim.run(target_height=cfg.part_c.target_height)

    total_main = sum(outcome.main_chain_blocks_by_miner.values()) or 1
    shares = {
        miner_id: {
            "main_chain_blocks": count,
            "share_percent": round(100.0 * count / total_main, 2),
        }
        for miner_id, count in outcome.main_chain_blocks_by_miner.items()
    }

    payload = {
        "part": "C",
        "main_chain_blocks_by_miner": shares,
        "total_main_chain_blocks": total_main,
        "main_chain_tip": outcome.main_chain_tip,
        "fork_points": outcome.fork_points,
        "orphan_blocks_by_miner": {
            miner_id: stats["orphan_blocks"]
            for miner_id, stats in outcome.miner_stats.items()
        },
    }
    _write_json(output_dir / "summary.json", payload)
    _write_blocks_csv(output_dir / "blocks.csv", outcome.blocks)
    return payload




def run_part_d(output_dir: Path, seed: int, cfg: SimulationConfig) -> dict:
    _ensure_dir(output_dir)
    results = []
    for delay in cfg.part_d.delays:
        miners = [
            MinerState("fast_miner", power=cfg.part_d.fast_power),
            MinerState("slow_miner", power=cfg.part_d.slow_power),
        ]
        sim = NetworkSimulator(miners, cfg.mining, seed=seed, propagation_delay=delay)
        outcome = sim.run(target_height=cfg.part_d.target_height)
        results.append(
            {
                "delta_seconds": delay,
                "time_to_height_40_seconds": outcome.total_time_to_height,
                "fork_points": outcome.fork_points,
                "orphan_blocks_by_miner": {
                    miner_id: stats["orphan_blocks"]
                    for miner_id, stats in outcome.miner_stats.items()
                },
                "main_chain_blocks_by_miner": dict(outcome.main_chain_blocks_by_miner),
            }
        )

    payload = {"part": "D", "results": results}
    _write_json(output_dir / "summary.json", payload)

    with (output_dir / "results.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["delta_seconds", "time_to_height_40_seconds", "fork_points", "fast_orphans", "slow_orphans"],
        )
        writer.writeheader()
        for row in results:
            writer.writerow(
                {
                    "delta_seconds": row["delta_seconds"],
                    "time_to_height_40_seconds": row["time_to_height_40_seconds"],
                    "fork_points": row["fork_points"],
                    "fast_orphans": row["orphan_blocks_by_miner"].get("fast_miner", 0),
                    "slow_orphans": row["orphan_blocks_by_miner"].get("slow_miner", 0),
                }
            )

    _plot_line(
        [r["delta_seconds"] for r in results],
        [r["time_to_height_40_seconds"] for r in results],
        "Part D: Time to Reach Height 40 vs Delay",
        "Propagation delay (s)",
        "Time to height 40 (s)",
        output_dir / "time_vs_delay.png",
    )
    return payload


def run_all(output_dir: Path, seed: int = 42) -> dict:
    cfg = SimulationConfig()
    _ensure_dir(output_dir)

    part_a = run_part_a(output_dir / "part_a", seed=seed, cfg=cfg)
    part_b = run_part_b(output_dir / "part_b", seed=seed, cfg=cfg)
    part_c = run_part_c(output_dir / "part_c", seed=seed, cfg=cfg)
    part_d = run_part_d(output_dir / "part_d", seed=seed, cfg=cfg)

    summary = {"part_a": part_a, "part_b": part_b, "part_c": part_c, "part_d": part_d}
    _write_json(output_dir / "all_results.json", summary)
    return summary
