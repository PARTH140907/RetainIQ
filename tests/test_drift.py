import numpy as np
from retainiq.drift import psi


def test_identical_data_has_no_drift():
    values = np.arange(1000)
    assert psi(values, values) == 0


def test_large_shift_is_detected():
    values = np.arange(1000)
    assert psi(values, values + 500) > 0.25


def test_change_in_a_mostly_zero_feature_is_detected():
    before = np.array([0] * 90 + [1] * 10)
    after = np.array([0] * 50 + [1] * 50)
    assert psi(before, after) > 0.25