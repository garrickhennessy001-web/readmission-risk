"""Metrics at a fixed programme capacity (e.g. the top 20% of patients)."""
import math

import numpy as np


def _top_k_mask(scores, capacity, seed):
    """True for the top `capacity` share of scores. Ties broken randomly with a fixed seed."""
    scores = np.asarray(scores, dtype=float)
    k = math.ceil(capacity * len(scores))
    tiebreak = np.random.default_rng(seed).random(len(scores))
    order = np.lexsort((tiebreak, -scores))      # score high first, then random tiebreak
    mask = np.zeros(len(scores), dtype=bool)
    mask[order[:k]] = True
    return mask


def recall_at_capacity(y_true, scores, capacity=0.20, seed=42):
    """Share of ALL positives that fall in the top `capacity` share of scores."""
    y_true = np.asarray(y_true)
    return y_true[_top_k_mask(scores, capacity, seed)].sum() / y_true.sum()


def precision_at_capacity(y_true, scores, capacity=0.20, seed=42):
    """Share of the top `capacity` share of scores that are positive."""
    y_true = np.asarray(y_true)
    return y_true[_top_k_mask(scores, capacity, seed)].mean()
