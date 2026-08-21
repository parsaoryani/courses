from __future__ import annotations

import argparse
from pathlib import Path

from selfish_mining_experiment import (
    run_all_selfish_mining_experiments,
    save_results_to_csv,
    generate_plots,
)
from readme_generator import generate_readme


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Selfish Mining Attack Analysis Framework"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("outputs"),
        help="Directory for saved outputs"
    )
    parser.add_argument(
        "--R-values",
        type=int,
        nargs="+",
        default=[3, 6, 12, 24, 48],
        help="Difficulty adjustment window values to test"
    )
    parser.add_argument(
        "--attacker-power",
        type=float,
        default=0.35,
        help="Attacker's hashing power fraction (default: 0.35 = 35%)"
    )
    parser.add_argument(
        "--gamma",
        type=float,
        default=0.0,
        help="Propagation parameter: fraction of honest hash power that mines "
             "on the attacker's block during a match race (default: 0.0)"
    )
    parser.add_argument(
        "--target-height",
        type=int,
        default=500,
        help="Target main chain height per simulation (default: 500)"
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Base random seed for reproducibility"
    )
    parser.add_argument(
        "--num-runs",
        type=int,
        default=20,
        help="Number of independent replicate seeds averaged per R value "
             "(default: 20). A single run is noisy; averaging separates "
             "genuine R-driven effects from single-seed luck."
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    
    print("=" * 80)
    print("SELFISH MINING ATTACK ANALYSIS FRAMEWORK")
    print("=" * 80)
    print(f"\nConfiguration:")
    print(f"  Attacker Power: {args.attacker_power:.0%}")
    print(f"  Honest Power: {1 - args.attacker_power:.0%}")
    print(f"  Gamma (propagation): {args.gamma}")
    print(f"  R Values to Test: {args.R_values}")
    print(f"  Target Main Chain Height: {args.target_height} blocks")
    print(f"  Output Directory: {args.output_dir}")
    print(f"  Base Random Seed: {args.seed}")
    print(f"  Replicate Seeds per R: {args.num_runs}")
    print()
    
    # Create output directories
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    plots_dir = output_dir / "plots"
    plots_dir.mkdir(parents=True, exist_ok=True)
    
    # Run all experiments
    print("Running Selfish Mining simulations...")
    print("-" * 80)
    results = run_all_selfish_mining_experiments(
        output_dir=output_dir,
        R_values=args.R_values,
        attacker_power=args.attacker_power,
        gamma=args.gamma,
        target_main_chain_height=args.target_height,
        seed=args.seed,
        num_runs=args.num_runs,
    )
    print("-" * 80)
    
    # Save results to CSV
    results_csv = output_dir / "results.csv"
    print(f"\nSaving results to {results_csv}...")
    save_results_to_csv(results, results_csv)
    
    # Generate plots
    print(f"Generating plots in {plots_dir}...")
    generate_plots(results, plots_dir)
    
    # Generate comprehensive README
    readme_path = output_dir / "README.md"
    print(f"Generating comprehensive analysis to {readme_path}...")
    generate_readme(results, readme_path, attacker_power=args.attacker_power)
    
    # Print summary
    print("\n" + "=" * 80)
    print("SIMULATION COMPLETE - SUMMARY")
    print("=" * 80)
    print(f"\n{'R':<5} {'Avg Time':<12} {'Revenue':<12} {'Waste Rate':<12} {'Forks':<8} {'Discarded':<12}")
    print("-" * 61)
    for r in results:
        print(
            f"{r.R:<5} {r.avg_block_generation_time:<12.4f} {r.attacker_relative_revenue:<12.4f} "
            f"{r.network_waste_rate:<12.4f} {r.num_forks:<8.1f} {r.num_discarded_blocks:<12.1f}"
        )
    
    print("\n" + "=" * 80)
    print(f"All results saved to: {output_dir.absolute()}")
    print(f"CSV results: {results_csv.absolute()}")
    print(f"Plots directory: {plots_dir.absolute()}")
    print(f"Analysis README: {readme_path.absolute()}")
    print("=" * 80)


if __name__ == "__main__":
    main()
