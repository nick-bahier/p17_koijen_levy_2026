"""Shared percentile ranks, OLS fits and bootstrap intervals for the P17 tables."""

import numpy as np
import statsmodels.api as sm

from settings import BOOTSTRAP_LEVEL, N_BOOTSTRAP, RANDOM_SEED


def percentile_rank(values):
    """Rank one evaluation period before splitting it into regression samples."""
    return values.rank(method="average", pct=True)


def fit_regression(data, outcome, predictors):
    """Fit one specification using ranked returns, ranked surprise and model scores.

    Supply ranks calculated over the full evaluation period. Return the OLS fit
    and percentile intervals for R² and adjusted R² from paired event resampling.
    """
    sample = data[[outcome, *predictors]].replace([np.inf, -np.inf], np.nan).dropna()
    y = sample[outcome]
    x = sm.add_constant(sample[predictors], has_constant="add")
    if len(y) <= x.shape[1] or y.nunique() < 2:
        raise ValueError(
            "Need varying returns and positive residual degrees of freedom."
        )
    if np.linalg.matrix_rank(x) < x.shape[1]:
        raise ValueError(
            "Predictors must be linearly independent of each other and the intercept."
        )

    fit = sm.OLS(y, x).fit()
    rng = np.random.default_rng(RANDOM_SEED)
    design = x.to_numpy()
    returns = y.to_numpy()
    draws = []
    for _ in range(N_BOOTSTRAP):
        rows = rng.integers(len(y), size=len(y))
        response = returns[rows]
        if response.min() == response.max():
            continue
        matrix = design[rows]
        beta, _, rank, _ = np.linalg.lstsq(matrix, response, rcond=None)
        if rank == matrix.shape[1]:
            residuals = response - matrix @ beta
            draws.append(
                1 - residuals @ residuals / np.sum((response - response.mean()) ** 2)
            )
    if not draws:
        raise ValueError("No bootstrap sample produced an identifiable regression.")
    tail = (1 - BOOTSTRAP_LEVEL) / 2
    interval = np.quantile(draws, [tail, 1 - tail])
    adjusted = 1 - (1 - interval) * (len(y) - 1) / fit.df_resid
    return fit, {"r2": tuple(interval), "adj_r2": tuple(adjusted)}
