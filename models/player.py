from dataclasses import dataclass
import numpy as np


@dataclass
class Player:
    """A player represents one candidate solution vector."""
    position: np.ndarray
    cost: float
    role: str = "player"
