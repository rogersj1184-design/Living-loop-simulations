"""Shared stats helpers (numpy/scipy only)."""
import numpy as np
from scipy.stats import rankdata


def auc(score, y):
    y = np.asarray(y, bool); n1 = y.sum(); n0 = (~y).sum()
    if n1 == 0 or n0 == 0: return np.nan
    r = rankdata(score); return (r[y].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def logloss(p, y):
    p = np.clip(p, 1e-6, 1 - 1e-6); return -np.mean(y * np.log(p) + (1 - y) * np.log(1 - p))


def sig(z): return 1 / (1 + np.exp(-np.clip(z, -50, 50)))
