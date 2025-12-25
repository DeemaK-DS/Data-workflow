import numpy as np
import pandas as pd

def bootstrap_diff_means(a, b, n_boot=2000, seed=0):
    a = pd.to_numeric(a, errors="coerce").dropna().to_numpy()
    b = pd.to_numeric(b, errors="coerce").dropna().to_numpy()

    if len(a) == 0 or len(b) == 0:
        raise ValueError("Empty data after cleaning")

    rng = np.random.default_rng(seed)
    diffs = []

    for _ in range(n_boot):
        a_s = rng.choice(a, size=len(a), replace=True)
        b_s = rng.choice(b, size=len(b), replace=True)
        diffs.append(a_s.mean() - b_s.mean())

    diffs = np.array(diffs)
    obs = a.mean() - b.mean()
    ci = np.percentile(diffs, [2.5, 97.5])

    return obs, ci
