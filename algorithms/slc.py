"""Soccer League Competition (SLC) optimizer.

Implements the four operators described by Moosavian & Roodsari (2014).
Where the paper leaves implementation details open, choices are documented
in README.md and in comments below.
"""
from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations
from typing import Callable, Optional

import numpy as np

Objective = Callable[[np.ndarray], float]


@dataclass
class Player:
    position: np.ndarray
    cost: float = float("inf")
    name: str = ""

    def clone(self) -> "Player":
        return Player(self.position.copy(), float(self.cost), self.name)


@dataclass
class Team:
    team_id: int
    fixed_players: list[Player]
    substitutes: list[Player]

    @property
    def star_player(self) -> Player:
        return min(self.fixed_players, key=lambda p: p.cost)

    @property
    def weakest_substitute(self) -> Player:
        return max(self.substitutes, key=lambda p: p.cost)

    @property
    def power(self) -> float:
        # Paper defines player power as 1 / cost and team power as its mean.
        # epsilon avoids division by zero when an exact root is found.
        eps = 1e-30
        all_players = self.fixed_players + self.substitutes
        return float(np.mean([1.0 / max(p.cost, eps) for p in all_players]))


@dataclass
class SLCResult:
    best_position: np.ndarray
    best_cost: float
    history: list[float]
    function_evaluations: int
    seasons_completed: int


class SoccerLeagueCompetition:
    def __init__(
        self,
        objective: Objective,
        bounds: tuple[float | np.ndarray, float | np.ndarray],
        dimension: int,
        n_teams: int = 3,
        n_fixed: int = 11,
        n_substitutes: int = 11,
        n_seasons: int = 200,
        beta: float = 1.0,
        theta: float = 0.7,
        chi1: float = 1.0,
        chi2: float = 0.5,
        mutation_players: int = 3,
        tolerance: float = 1e-10,
        seed: Optional[int] = None,
    ):
        if dimension < 1:
            raise ValueError("dimension must be >= 1")
        if n_teams < 2:
            raise ValueError("n_teams must be >= 2")
        if n_fixed < 1 or n_substitutes < 1:
            raise ValueError("n_fixed and n_substitutes must be >= 1")
        if n_seasons < 1:
            raise ValueError("n_seasons must be >= 1")
        if not (0 <= theta <= beta):
            raise ValueError("Require 0 <= theta <= beta")
        if chi1 < 0 or chi2 < 0:
            raise ValueError("chi1 and chi2 must be non-negative")

        self.objective = objective
        self.dimension = dimension
        self.lower = np.broadcast_to(np.asarray(bounds[0], dtype=float), (dimension,)).copy()
        self.upper = np.broadcast_to(np.asarray(bounds[1], dtype=float), (dimension,)).copy()
        if np.any(self.lower >= self.upper):
            raise ValueError("Every lower bound must be smaller than upper bound")

        self.n_teams = n_teams
        self.n_fixed = n_fixed
        self.n_substitutes = n_substitutes
        self.n_seasons = n_seasons
        self.beta = beta
        self.theta = theta
        self.chi1 = chi1
        self.chi2 = chi2
        self.mutation_players = mutation_players
        self.tolerance = tolerance
        self.rng = np.random.default_rng(seed)
        self.function_evaluations = 0
        self.teams: list[Team] = []
        self.best_player: Optional[Player] = None

    def _evaluate(self, x: np.ndarray) -> float:
        self.function_evaluations += 1
        value = float(self.objective(np.asarray(x, dtype=float)))
        if not np.isfinite(value):
            return float("inf")
        return max(value, 0.0)

    def _make_player(self, position: np.ndarray, name: str = "") -> Player:
        x = np.clip(np.asarray(position, dtype=float), self.lower, self.upper)
        return Player(x.copy(), self._evaluate(x), name)

    def _random_player(self, name: str = "") -> Player:
        x = self.rng.uniform(self.lower, self.upper)
        return self._make_player(x, name)

    def _all_players(self) -> list[Player]:
        return [
            p
            for team in self.teams
            for p in (team.fixed_players + team.substitutes)
        ]

    def _refresh_best(self) -> None:
        candidate = min(self._all_players(), key=lambda p: p.cost)
        if self.best_player is None or candidate.cost < self.best_player.cost:
            self.best_player = candidate.clone()

    def _initialize_league(self) -> None:
        total = self.n_teams * (self.n_fixed + self.n_substitutes)
        players = [self._random_player(f"P{i + 1}") for i in range(total)]
        players.sort(key=lambda p: p.cost)

        # Paper says players are assessed and allocated to teams by power.
        # Round-robin allocation of sorted players balances initial team quality.
        buckets = [[] for _ in range(self.n_teams)]
        for index, player in enumerate(players):
            team_index = index % self.n_teams
            buckets[team_index].append(player)

        self.teams = []
        for team_id, bucket in enumerate(buckets):
            bucket.sort(key=lambda p: p.cost)
            fixed = [p.clone() for p in bucket[: self.n_fixed]]
            subs = [p.clone() for p in bucket[self.n_fixed :]]
            self.teams.append(Team(team_id + 1, fixed, subs))
        self._refresh_best()

    def _imitation_operator(self, winner: Team) -> None:
        sp = winner.star_player.position.copy()
        ssp = self.best_player.position.copy()
        for player in winner.fixed_players:
            old_cost = player.cost
            mu1 = self.rng.uniform(self.theta, self.beta)
            mu2 = self.rng.uniform(0.0, self.theta)
            tau1 = self.rng.uniform(0.0, 2.0)
            tau2 = self.rng.uniform(0.0, 2.0)

            candidate1 = (
                mu1 * player.position
                + tau1 * (ssp - player.position)
                + tau2 * (sp - player.position)
            )
            candidate1 = np.clip(candidate1, self.lower, self.upper)
            cost1 = self._evaluate(candidate1)
            if cost1 < old_cost:
                player.position, player.cost = candidate1, cost1
                continue

            candidate2 = (
                mu2 * player.position
                + tau1 * (ssp - player.position)
                + tau2 * (sp - player.position)
            )
            candidate2 = np.clip(candidate2, self.lower, self.upper)
            cost2 = self._evaluate(candidate2)
            if cost2 < old_cost:
                player.position, player.cost = candidate2, cost2

    def _provocation_operator(self, winner: Team) -> None:
        if not winner.substitutes:
            return
        substitute = winner.weakest_substitute
        center = np.mean([p.position for p in winner.fixed_players], axis=0)
        old_cost = substitute.cost

        candidate1 = center + self.chi1 * (center - substitute.position)
        candidate1 = np.clip(candidate1, self.lower, self.upper)
        cost1 = self._evaluate(candidate1)
        if cost1 < old_cost:
            substitute.position, substitute.cost = candidate1, cost1
            return

        candidate2 = center + self.chi2 * (substitute.position - center)
        candidate2 = np.clip(candidate2, self.lower, self.upper)
        cost2 = self._evaluate(candidate2)
        if cost2 < old_cost:
            substitute.position, substitute.cost = candidate2, cost2
            return

        # As described in the paper: if neither move improves the substitute,
        # replace this weakest reserve with a newly generated random player.
        replacement = self._random_player(substitute.name)
        substitute.position, substitute.cost = replacement.position, replacement.cost

    def _mutation_operator(self, loser: Team) -> None:
        count = min(self.mutation_players, len(loser.fixed_players))
        if count <= 0:
            return
        chosen = self.rng.choice(len(loser.fixed_players), size=count, replace=False)
        for index in chosen:
            player = loser.fixed_players[int(index)]
            # The paper says selected players' positions are randomly changed,
            # but does not specify a mutation equation. We re-sample the full
            # decision vector uniformly inside the search bounds.
            candidate = self.rng.uniform(self.lower, self.upper)
            cost = self._evaluate(candidate)
            if cost < player.cost:
                player.position, player.cost = candidate, cost

    def _substitution_operator(self, loser: Team) -> None:
        if len(loser.substitutes) < 2:
            return
        # Paper proposes as many tested pairs as the number of substitutes.
        for _ in range(len(loser.substitutes)):
            j, k = self.rng.choice(len(loser.substitutes), size=2, replace=False)
            player_j, player_k = loser.substitutes[int(j)], loser.substitutes[int(k)]
            alpha = self.rng.uniform(0.0, 1.0, size=self.dimension)
            new_j = alpha * player_j.position + (1.0 - alpha) * player_k.position
            new_k = alpha * player_k.position + (1.0 - alpha) * player_j.position
            new_j = np.clip(new_j, self.lower, self.upper)
            new_k = np.clip(new_k, self.lower, self.upper)
            cost_j = self._evaluate(new_j)
            cost_k = self._evaluate(new_k)

            # The article does not give an explicit acceptance test for the
            # pair. We accept the pair only if its mean cost improves.
            old_pair_mean = (player_j.cost + player_k.cost) / 2.0
            new_pair_mean = (cost_j + cost_k) / 2.0
            if new_pair_mean < old_pair_mean:
                player_j.position, player_j.cost = new_j, cost_j
                player_k.position, player_k.cost = new_k, cost_k

    def _play_match(self, team_a: Team, team_b: Team) -> None:
        # Team power is mean player power; higher power has higher win chance.
        power_a = team_a.power
        power_b = team_b.power
        total = power_a + power_b
        if not np.isfinite(total) or total <= 0:
            probability_a = 0.5
        else:
            probability_a = power_a / total

        winner, loser = (
            (team_a, team_b)
            if self.rng.random() < probability_a
            else (team_b, team_a)
        )

        self._imitation_operator(winner)
        self._provocation_operator(winner)
        self._mutation_operator(loser)
        self._substitution_operator(loser)
        self._refresh_best()

    def _play_season(self) -> None:
        # One match per pair, consistent with the paper's total-match formula
        # M(M-1)/2. The prose also mentions home-and-away; this implementation
        # follows the displayed formula and runs each pair once per season.
        for i, j in combinations(range(len(self.teams)), 2):
            self._play_match(self.teams[i], self.teams[j])

    def solve(self, callback: Optional[Callable[[int, float], None]] = None) -> SLCResult:
        self.function_evaluations = 0
        self.best_player = None
        self._initialize_league()
        history = [self.best_player.cost]

        completed = 0
        for season in range(1, self.n_seasons + 1):
            self._play_season()
            completed = season
            history.append(self.best_player.cost)
            if callback:
                callback(season, self.best_player.cost)
            if self.best_player.cost <= self.tolerance:
                break

        return SLCResult(
            best_position=self.best_player.position.copy(),
            best_cost=float(self.best_player.cost),
            history=history,
            function_evaluations=self.function_evaluations,
            seasons_completed=completed,
        )
