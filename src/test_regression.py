"""Checks for the shared regression calculations."""

import numpy as np
import pandas as pd
import pytest

from regression import fit_regression, percentile_rank


def test_percentile_rank():
    """Ties share their average rank and missing values do not enter the count."""
    values = pd.Series([20, 10, 20, np.nan, 40])
    expected = pd.Series([0.625, 0.25, 0.625, np.nan, 1.0])
    pd.testing.assert_series_equal(percentile_rank(values), expected)


def test_joint_regression():
    """A known two-predictor fit has exact slopes and unit R² in every valid draw."""
    data = pd.DataFrame({"surprise": [1, 2, 3, 4, 5, 6], "score": [0, 1, 0, 1, 0, 1]})
    data["return"] = 1 + 2 * data.surprise - 3 * data.score
    data.loc[6] = [np.nan, 1, 100]
    fit, intervals = fit_regression(data, "return", ["surprise", "score"])
    assert fit.nobs == 6
    np.testing.assert_allclose(fit.params, [1, 2, -3])
    np.testing.assert_allclose([fit.rsquared, fit.rsquared_adj], 1)
    np.testing.assert_allclose([intervals["r2"], intervals["adj_r2"]], 1)


def test_noisy_regression():
    """A noisy fit has nonzero bootstrap uncertainty and repeatable bounds."""
    data = pd.DataFrame({"x": np.arange(24), "y": np.arange(24) % 7})
    fit, intervals = fit_regression(data, "y", ["x"])
    lower, upper = intervals["r2"]
    assert 0 <= lower < fit.rsquared < upper <= 1
    assert intervals["adj_r2"] == pytest.approx(
        1 - (1 - np.array([lower, upper])) * 23 / 22
    )
    assert intervals == fit_regression(data, "y", ["x"])[1]


def test_constant_predictor():
    """A constant predictor cannot be estimated alongside the intercept."""
    data = pd.DataFrame({"x": [1, 1, 1], "y": [0, 1, 2]})
    with pytest.raises(ValueError, match="linearly independent"):
        fit_regression(data, "y", ["x"])
