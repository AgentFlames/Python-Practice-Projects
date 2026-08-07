"""CLI entry point for the Mega Monopoly landing-frequency simulator."""

import argparse
import os
from multiprocessing import Pool

import numpy as np

import board
import viz
from engine import simulate_game


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Simulate Mega Monopoly movement and rank landing frequency."
    )
    parser.add_argument("--games", type=int, default=100)
    parser.add_argument("--turns", type=int, default=200)
    parser.add_argument("--players", type=int, default=4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument(
        "--workers", type=int, default=0,
        help="0 (default) uses every CPU; 1 runs single-process.",
    )
    parser.add_argument("--out-dir", default="results")
    return parser.parse_args(argv)


def run(games, turns, players, seed, workers):
    """Simulate `games` independent games and return summed (53,) counts."""
    jobs = [(seed + i, players, turns) for i in range(games)]
    if workers == 1:
        results = [simulate_game(*job) for job in jobs]
    else:
        processes = workers if workers > 0 else (os.cpu_count() or 1)
        with Pool(processes) as pool:
            results = pool.starmap(simulate_game, jobs)
    total = np.zeros(board.NUM_SLOTS, dtype=np.int64)
    for result in results:
        total += result
    return total


def main():
    args = parse_args()
    total = run(args.games, args.turns, args.players, args.seed, args.workers)
    print(f"{total.sum():,} landings over {args.games:,} games "
          f"x {args.turns} turns x {args.players} players\n")
    print(viz.top_table(total, n=10))
    print()
    for row in viz.group_stats(total):
        print(f"{row['group']:<10} total {row['total']:>10,}   "
              f"mean/property {row['mean_per_property']:>10,.1f}")
    viz.render_all(total, args.out_dir)
    print(f"\nCharts and CSV written to {args.out_dir}/")
    return total


if __name__ == "__main__":
    main()
