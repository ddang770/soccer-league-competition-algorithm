"""Flask web interface for visualizing the SLC optimizer."""
from __future__ import annotations

from flask import Flask, jsonify, render_template, request
import numpy as np

from algorithms.slc import SoccerLeagueCompetition
from problems.nonlinear_systems import PROBLEMS

app = Flask(__name__)


@app.get("/")
def index():
    problem_options = [
        {"id": key, "name": problem.name, "description": problem.description,
         "dimension": problem.dimension}
        for key, problem in PROBLEMS.items()
    ]
    return render_template("index.html", problems=problem_options)


@app.post("/api/run")
def run_slc():
    data = request.get_json(silent=True) or {}
    problem_key = data.get("problem", "simple")
    if problem_key not in PROBLEMS:
        return jsonify({"error": "Bài toán không hợp lệ."}), 400

    try:
        seasons = int(data.get("seasons", 300))
        seed = int(data.get("seed", 42))
        n_teams = int(data.get("teams", 3))
        if not 1 <= seasons <= 10000:
            raise ValueError("Số mùa giải phải nằm trong khoảng 1–10000.")
        if not 2 <= n_teams <= 8:
            raise ValueError("Số đội phải nằm trong khoảng 2–8.")
    except (TypeError, ValueError) as exc:
        return jsonify({"error": str(exc) or "Tham số không hợp lệ."}), 400

    problem = PROBLEMS[problem_key]
    solver = SoccerLeagueCompetition(
        objective=problem.objective,
        bounds=(problem.lower, problem.upper),
        dimension=problem.dimension,
        n_teams=n_teams,
        n_fixed=11,
        n_substitutes=11,
        n_seasons=seasons,
        beta=1.0,
        theta=0.7,
        chi1=1.0,
        chi2=0.5,
        tolerance=1e-10,
        seed=seed,
    )
    result = solver.solve()

    team_data = []
    for team in solver.teams:
        team_data.append({
            "id": team.team_id,
            "power": float(team.power),
            "star_cost": float(team.star_player.cost),
            "fixed_count": len(team.fixed_players),
            "substitute_count": len(team.substitutes),
            "players": [
                {"name": p.name or f"Player {i + 1}", "cost": float(p.cost),
                 "type": "Đội hình chính"}
                for i, p in enumerate(team.fixed_players)
            ] + [
                {"name": p.name or f"Substitute {i + 1}", "cost": float(p.cost),
                 "type": "Dự bị"}
                for i, p in enumerate(team.substitutes)
            ],
        })

    residuals = problem.residual(result.best_position)
    return jsonify({
        "problem": problem.name,
        "description": problem.description,
        "dimension": problem.dimension,
        "best_position": [float(v) for v in result.best_position],
        "best_cost": float(result.best_cost),
        "residuals": [float(v) for v in residuals],
        "history": [float(v) for v in result.history],
        "seasons_completed": result.seasons_completed,
        "function_evaluations": result.function_evaluations,
        "tolerance_reached": result.best_cost <= 1e-10,
        "teams": team_data,
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
