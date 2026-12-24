import numpy as np


def psi(reference, current, bins=10):
    """Population Stability Index: how far `current` moved from `reference`."""
    reference, current = np.asarray(reference), np.asarray(current)
    # Bin edges come from the reference data only
    edges = np.unique(np.quantile(reference, np.linspace(0, 1, bins + 1)[1:-1]))

    def shares(values):
        counts = np.bincount(np.searchsorted(edges, values),
                             minlength=len(edges) + 1)
        return np.clip(counts / len(values), 1e-4, None)   # avoid log(0)

    old, new = shares(reference), shares(current)
    return float(np.sum((new - old) * np.log(new / old)))