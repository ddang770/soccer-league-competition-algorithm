import numpy as np
from algorithms.slc import SoccerLeagueCompetition
from problems.nonlinear_systems import PROBLEMS

def test_solver_returns_finite_result():
    p = PROBLEMS["simple"]
    solver = SoccerLeagueCompetition(
        objective=p.objective, bounds=(p.lower, p.upper),
        dimension=p.dimension, n_teams=3, n_fixed=5,
        n_substitutes=5, n_seasons=5, seed=7
    )
    result = solver.solve()
    assert result.best_position.shape == (2,)
    assert np.isfinite(result.best_cost)
    assert result.function_evaluations > 0

if __name__ == "__main__":
    test_solver_returns_finite_result()
    print("Smoke test passed.")
