from dataclasses import dataclass
from algorithms.slc import Player


@dataclass
class Team:
    team_id: int
    fixed_players: list[Player]
    substitutes: list[Player]

    @property
    def star_player(self) -> Player:
        return min(self.fixed_players, key=lambda player: player.cost)

    @property
    def team_power(self) -> float:
        eps = 1e-30
        return sum(1.0 / max(p.cost, eps)
                   for p in self.fixed_players + self.substitutes) / (
                       len(self.fixed_players) + len(self.substitutes)
                   )
