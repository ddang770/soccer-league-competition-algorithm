from dataclasses import dataclass
from algorithms.slc import Team


@dataclass
class League:
    teams: list[Team]

    @property
    def super_star_player(self):
        players = [p for team in self.teams
                   for p in team.fixed_players + team.substitutes]
        return min(players, key=lambda player: player.cost)

    def standings(self):
        return sorted(self.teams, key=lambda team: team.power, reverse=True)
