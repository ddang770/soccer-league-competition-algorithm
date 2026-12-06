import numpy as np


def summarize(values):
    values = np.asarray(values, dtype=float)
    return {
        "best": float(np.min(values)),
        "worst": float(np.max(values)),
        "mean": float(np.mean(values)),
        "std": float(np.std(values)),
        "median": float(np.median(values)),
    }
