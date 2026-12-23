import numpy as np
import pytest

from src.features import icd9_group


@pytest.mark.parametrize("code, expected", [
    ("428", "Circulatory"),
    ("459.9", "Circulatory"),     # edge of the 390-459 range
    ("250.83", "Diabetes"),
    ("786", "Respiratory"),
    ("715", "Musculoskeletal"),
    ("162", "Neoplasms"),
    ("996", "Injury"),
    ("V57", "Other"),
    ("E909", "Other"),
    ("276", "Other"),             # in no group
    (np.nan, "Missing"),
])
def test_icd9_group(code, expected):
    assert icd9_group(code) == expected
