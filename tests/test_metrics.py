import numpy as np

from src.metrics import precision_at_capacity, recall_at_capacity

# 10 patients, 3 readmitted. Top 20% = the 2 highest scores (0.9 and 0.8): 1 of them readmitted.
Y = np.array([1, 0, 0, 1, 0, 0, 0, 1, 0, 0])
S = np.array([.9, .8, .1, .7, .2, .3, .1, .05, .4, .6])


def test_recall_at_capacity():
    assert recall_at_capacity(Y, S, 0.2) == 1 / 3


def test_precision_at_capacity():
    assert precision_at_capacity(Y, S, 0.2) == 0.5


def test_perfect_model_catches_everyone_it_can():
    assert recall_at_capacity(Y, Y.astype(float), 0.3) == 1.0
