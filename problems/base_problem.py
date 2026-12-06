from __future__ import annotations
from dataclasses import dataclass
from typing import Callable
import numpy as np


@dataclass
class NonlinearSystem:
    name: str
    dimension: int
    residual: Callable[[np.ndarray], np.ndarray]
    lower: float | np.ndarray
    upper: float | np.ndarray
    description: str = ""

    def objective(self, x: np.ndarray) -> float:
        values = np.asarray(self.residual(np.asarray(x, dtype=float)), dtype=float)
        if values.shape != (self.dimension,):
            raise ValueError(
                f"{self.name}: residual must return shape ({self.dimension},), "
                f"got {values.shape}"
            )
        return float(np.sum(values ** 2))
