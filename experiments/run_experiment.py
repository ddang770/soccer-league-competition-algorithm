from __future__ import annotations
import argparse
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from algorithms.slc import SoccerLeagueCompetition
from problems.nonlinear_systems import PROBLEMS
from utils.metrics import summarize


def run(problem_key: str, runs: int, seasons: int, seed: int, output_dir: str):
    problem = PROBLEMS[problem_key]
    os.makedirs(output_dir, exist_ok=True)
    rows = []
    histories = []

    for run_id in range(runs):
        solver = SoccerLeagueCompetition(
            objective=problem.objective,
            bounds=(problem.lower, problem.upper),
            dimension=problem.dimension,
            n_teams=3,
            n_fixed=11,
            n_substitutes=11,
            n_seasons=seasons,
            beta=1.0,
            theta=0.7,
            chi1=1.0,
            chi2=0.5,
            tolerance=1e-10,
            seed=seed + run_id,
        )
        result = solver.solve()
        histories.append(result.history)
        rows.append({
            "run": run_id + 1,
            "best_cost": result.best_cost,
            "function_evaluations": result.function_evaluations,
            "seasons_completed": result.seasons_completed,
            "best_position": np.array2string(result.best_position, precision=10),
        })
        print(
            f"Run {run_id + 1:02d}/{runs}: "
            f"cost={result.best_cost:.6e}, "
            f"seasons={result.seasons_completed}, "
            f"FEs={result.function_evaluations}"
        )

    df = pd.DataFrame(rows)
    csv_path = os.path.join(output_dir, f"{problem_key}_runs.csv")
    df.to_csv(csv_path, index=False)

    stats = summarize(df["best_cost"].to_numpy())
    stats_path = os.path.join(output_dir, f"{problem_key}_summary.txt")
    with open(stats_path, "w", encoding="utf-8") as f:
        f.write(f"Problem: {problem.name}\n")
        f.write(f"Description: {problem.description}\n")
        for key, value in stats.items():
            f.write(f"{key}: {value:.12e}\n")

    plt.figure(figsize=(9, 5))
    for index, history in enumerate(histories):
        plt.plot(history, alpha=0.55, label=f"Run {index + 1}" if runs <= 5 else None)
    plt.yscale("log")
    plt.xlabel("Season")
    plt.ylabel("Best objective value (log scale)")
    plt.title(f"SLC convergence - {problem.name}")
    if runs <= 5:
        plt.legend()
    plt.grid(True, which="both", linestyle="--", alpha=0.35)
    plt.tight_layout()
    plot_path = os.path.join(output_dir, f"{problem_key}_convergence.png")
    plt.savefig(plot_path, dpi=160)
    plt.close()

    print("\nSummary:")
    for key, value in stats.items():
        print(f"  {key:>8}: {value:.6e}")
    print(f"\nSaved:\n  {csv_path}\n  {stats_path}\n  {plot_path}")


def main():
    parser = argparse.ArgumentParser(description="Run SLC nonlinear-system experiments")
    parser.add_argument("--problem", choices=PROBLEMS.keys(), default="simple")
    parser.add_argument("--runs", type=int, default=5)
    parser.add_argument("--seasons", type=int, default=200)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", default="results")
    args = parser.parse_args()
    run(args.problem, args.runs, args.seasons, args.seed, args.output)


if __name__ == "__main__":
    main()
