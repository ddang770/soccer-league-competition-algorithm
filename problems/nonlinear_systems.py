import numpy as np
from .base_problem import NonlinearSystem


def system_2d(x: np.ndarray) -> np.ndarray:
    x1, x2 = x
    return np.array([x1**2 + x2**2 - 1.0, x1 - x2])


def case_study_2_10d(x: np.ndarray) -> np.ndarray:
    """Case study 2 from the supplied 2014 paper."""
    x = np.asarray(x, dtype=float)
    f = np.zeros(10, dtype=float)
    f[0] = (3.0 - 5.0 * x[0]) * x[0] + 1.0 - 2.0 * x[1]
    for i in range(1, 9):
        f[i] = (3.0 - 5.0 * x[i]) * x[i] + 1.0 - x[i - 1] - 2.0 * x[i + 1]
    f[9] = (3.0 - 5.0 * x[9]) * x[9] + 1.0 - x[8]
    return f


def case_study_3(x: np.ndarray) -> np.ndarray:
    """Cyclic system from case study 3 in the supplied paper."""
    x = np.asarray(x, dtype=float)
    f = x * np.roll(x, -1) - 1.0
    return f


PROBLEMS = {
    "simple": NonlinearSystem(
        name="Simple 2-variable system",
        dimension=2,
        residual=system_2d,
        lower=-2.0,
        upper=2.0,
        description="x1^2 + x2^2 - 1 = 0; x1 - x2 = 0",
    ),
    "paper_case2": NonlinearSystem(
        name="Paper case study 2 (10 variables)",
        dimension=10,
        residual=case_study_2_10d,
        lower=-1.0,
        upper=0.0,
        description="10-variable nonlinear system from the paper, case study 2",
    ),
    "paper_case3": NonlinearSystem(
        name="Paper case study 3 (cyclic system)",
        dimension=10,
        residual=case_study_3,
        lower=0.5,
        upper=1.5,
        description="x_i*x_(i+1)-1=0 with cyclic final equation",
    ),
}
