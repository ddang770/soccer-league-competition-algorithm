import argparse
import numpy as np

from algorithms.slc import SoccerLeagueCompetition
from problems.nonlinear_systems import PROBLEMS


def main():
    parser = argparse.ArgumentParser(description="Soccer League Competition Solver")
    parser.add_argument("--problem", choices=PROBLEMS.keys(), default="simple")
    parser.add_argument("--seasons", type=int, default=300)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    problem = PROBLEMS[args.problem]
    solver = SoccerLeagueCompetition(
        objective=problem.objective,
        bounds=(problem.lower, problem.upper),
        dimension=problem.dimension,
        n_teams=3,
        n_fixed=11,
        n_substitutes=11,
        n_seasons=args.seasons,
        beta=1.0,
        theta=0.7,
        chi1=1.0,
        chi2=0.5,
        tolerance=1e-10,
        seed=args.seed,
    )

    print("=" * 65)
    print("SOCCER LEAGUE COMPETITION (SLC) - NONLINEAR SYSTEM SOLVER")
    print("=" * 65)
    print(f"Problem: {problem.name}")
    print(f"Description: {problem.description}")
    print("Running...\n")

    result = solver.solve(
        callback=lambda season, best: print(
            f"Season {season:4d} | best objective = {best:.10e}"
        ) if season == 1 or season % 10 == 0 else None
    )

    residuals = problem.residual(result.best_position)
    print("\n" + "=" * 65)
    print("RESULT")
    print("=" * 65)
    print("Best solution:")
    for i, value in enumerate(result.best_position, start=1):
        print(f"  x{i} = {value:.12f}")
    print(f"\nObjective F(x): {result.best_cost:.12e}")
    print("Residual vector:")
    print(np.array2string(residuals, precision=12))
    print(f"\nSeasons completed: {result.seasons_completed}")
    print(f"Function evaluations: {result.function_evaluations}")
    if result.best_cost <= 1e-10:
        print("Status: tolerance reached")
    else:
        print("Status: maximum seasons reached (tolerance not reached)")


if __name__ == "__main__":
    main()
