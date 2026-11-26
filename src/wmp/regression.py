"""Weighted regressions with standard errors clustered by woman, for the KLoWF models (D-027).

Both models use probability weights and the cluster-robust sandwich of Stata's
`[pweight=w], vce(cluster OPID)`, with the small-sample factor G/(G-1) * (N-1)/(N-K) (G
women, N rows, K parameters). Confidence intervals and p-values use a t distribution with G-1
degrees of freedom. statsmodels 0.15 gives exactly the hand-computed sandwich for both models.

Formulas are patsy formulas and can use `C`, `I`, `Treatment` and `np` (e.g. `np.log`).
Boolean columns (numpy `bool` or pandas `boolean`) enter as 0/1 numbers, because patsy cannot
read the pandas `boolean` type and would split a boolean outcome into two columns. Rows with a
missing value in any variable of the formula are dropped and counted (`Fit.n_dropped`).
"""

import re
import warnings
from dataclasses import dataclass

import numpy as np
import pandas as pd
import patsy
import scipy.linalg
import statsmodels.api as sm
from scipy import special, stats
from statsmodels.tools.sm_exceptions import SpecificationWarning

MIN_EVENTS_PER_PARAMETER = 10   # D-027 power rule
CONFIDENCE = 0.95
FORMULA_ENV = patsy.EvalEnvironment([{"np": np}])
# A logit fitted probability this close to 0 or 1 means separation: on synthetic data, a
# category with no events reaches 1e-17, while a steep age gradient without one stays above 1e-6
SEPARATION_TOLERANCE = 1e-10


@dataclass(frozen=True)
class Fit:
    """A fitted model, the rows it used and its tidy coefficient table (`table`).

    `table` has one row per parameter, in the outcome's units (for a 0/1 outcome, a probability:
    multiply by 100 for percentage points; log-odds for a logit), with `n_rows`, `n_women`,
    `n_events` and `n_params` repeated on each row. `result` keeps the estimates and the
    clustered covariance but not the data arrays (`remove_data`), so that many fits fit in memory.
    """
    kind: str                       # "linear" or "logit"
    formula: str
    result: object                  # statsmodels results, without its data arrays
    design_info: patsy.DesignInfo   # to rebuild the design for `marginal_effects`
    data: pd.DataFrame              # the rows used and the formula's columns, booleans as 0/1
    weights: np.ndarray             # ones when unweighted
    n_rows: int
    n_women: int
    n_events: int | None            # rows with outcome 1; None if the outcome is not 0/1
    n_params: int
    n_dropped: int
    table: pd.DataFrame


def _numeric_booleans(data):
    """Copy of `data` with boolean columns as float 0/1 (pandas `NA` becomes NaN)."""
    booleans = [c for c, t in data.dtypes.items() if pd.api.types.is_bool_dtype(t)]
    return data.astype(dict.fromkeys(booleans, "float64"))


def _check_rank(X):
    """Raise if a column of the design adds nothing to the others, naming those columns."""
    rank = np.linalg.matrix_rank(X.to_numpy())
    if rank < X.shape[1]:
        _, _, order = scipy.linalg.qr(X.to_numpy(), mode="economic", pivoting=True)
        redundant = list(X.columns[order[rank:]])
        raise ValueError(f"the design matrix is collinear: {redundant} add nothing to the other "
                         "columns (an unused category, or a variable constant in this sample?)")


def _design(formula, data, groups, weights=None):
    """Outcome, design matrix and rows (formula columns, groups and weights) of the rows with no
    missing value in the formula, and how many rows were dropped."""
    if not data.index.is_unique:
        raise ValueError("`data` needs a unique index, to know which rows were used")
    data = _numeric_booleans(data)
    y, X = patsy.dmatrices(formula, data, eval_env=FORMULA_ENV, NA_action="drop",
                           return_type="dataframe")
    if y.shape[1] != 1:
        raise ValueError(f"the outcome must be one numeric column, not {list(y.columns)}")
    _check_rank(X)
    names = set(re.findall(r"[A-Za-z_]\w*", formula)) | {groups, weights}
    rows = data.loc[X.index, [c for c in data.columns if c in names]]
    if rows[groups].isna().any():
        raise ValueError(f"`{groups}` is missing in some rows")
    return y.iloc[:, 0], X, rows, len(data) - len(rows)


def _counts(y, X, rows, groups):
    """Rows, women, events (rows with outcome 1, None if it is not 0/1) and parameters."""
    return {"n_rows": len(rows), "n_women": rows[groups].nunique(),
            "n_events": int(y.sum()) if y.isin([0, 1]).all() else None, "n_params": X.shape[1]}


def _events_per_parameter(counts):
    """D-027 power rule: the less frequent of the two outcomes (births, in the birth models) per
    column of the design matrix, intercept included (the stricter count)."""
    events = counts["n_events"]
    return min(events, counts["n_rows"] - events) / counts["n_params"]


def power_check(formula, data, groups="OPID"):
    """Counts and events per parameter of a 0/1 outcome, to report before fitting (the fits
    enforce the rule too). Rows with a missing value in the formula are left out, as in the fit."""
    y, X, rows, _ = _design(formula, data, groups)
    counts = _counts(y, X, rows, groups)
    if counts["n_events"] is None:
        raise ValueError("the power rule needs a 0/1 outcome")
    per_parameter = _events_per_parameter(counts)
    return pd.Series({**counts, "events_per_parameter": per_parameter,
                      "passes": per_parameter >= MIN_EVENTS_PER_PARAMETER})


def _weights(rows, weights):
    """Weights of the fitted rows; they must all be positive and known."""
    if weights is None:
        return np.ones(len(rows))
    w = rows[weights].to_numpy(dtype=float)
    bad = int((~(w > 0)).sum())   # also counts NaN
    if bad:
        # Dropping them here would give the weighted and unweighted fits different rows
        raise ValueError(f"{bad} rows have a missing or zero `{weights}`: leave them out of "
                         "the sample (and count them) before fitting")
    return w


def _prepare(formula, data, weights, groups):
    """Everything a fit needs, with the D-027 power rule checked for a 0/1 outcome."""
    y, X, rows, n_dropped = _design(formula, data, groups, weights)
    counts = _counts(y, X, rows, groups)
    if counts["n_events"] is not None:
        per_parameter = _events_per_parameter(counts)
        if per_parameter < MIN_EVENTS_PER_PARAMETER:
            raise ValueError(f"{per_parameter:.1f} events per parameter, under the "
                             f"{MIN_EVENTS_PER_PARAMETER} of the power rule (D-027)")
    clusters = {"cov_type": "cluster", "use_t": True,
                "cov_kwds": {"groups": pd.factorize(rows[groups])[0]}}
    return y, X, rows, n_dropped, counts, _weights(rows, weights), clusters


def _fit(kind, formula, result, X, rows, weights, n_dropped, counts):
    """Tidy table (one row per parameter: estimate, clustered SE, 95% CI, p-value) and `Fit`."""
    ci = result.conf_int(alpha=1 - CONFIDENCE)
    table = (pd.DataFrame({"estimate": result.params, "std_error": result.bse,
                           "ci_low": ci[0], "ci_high": ci[1], "p_value": result.pvalues})
             .rename_axis("term").reset_index().assign(**counts))
    result.remove_data()
    return Fit(kind=kind, formula=formula, result=result, design_info=X.design_info, data=rows,
               weights=weights, n_dropped=n_dropped, table=table, **counts)


def fit_linear(formula, data, weights=None, groups="OPID"):
    """Weighted least squares with standard errors clustered by `groups`.

    With a 0/1 outcome this is the linear probability model of D-027: each coefficient is a
    difference in probability, and the power rule is checked before fitting. With any other
    outcome (e.g. `children`, model A) it is an ordinary weighted regression.

    `weights` is the name of a column of positive weights, or None for an unweighted fit.
    """
    y, X, rows, n_dropped, counts, w, clusters = _prepare(formula, data, weights, groups)
    result = sm.WLS(y, X, weights=w).fit(**clusters)
    return _fit("linear", formula, result, X, rows, w, n_dropped, counts)


def fit_logit(formula, data, weights=None, groups="OPID"):
    """Weighted logit (a binomial GLM) with standard errors clustered by `groups`.

    The outcome must be 0/1; the power rule is checked before fitting, and a fit with separation
    (a category or cell with no events, or only events) raises. Coefficients are log-odds: use
    `marginal_effects` for differences in probability comparable with `fit_linear`.
    """
    y, X, rows, n_dropped, counts, w, clusters = _prepare(formula, data, weights, groups)
    if counts["n_events"] is None:
        raise ValueError("the logit needs a 0/1 outcome")
    model = sm.GLM(y, X, family=sm.families.Binomial(),
                   var_weights=None if weights is None else w)
    with warnings.catch_warnings():
        # statsmodels warns for any clustered covariance with weights; the result is checked
        # against the hand-computed sandwich (module docstring), so the warning is not needed
        warnings.filterwarnings("ignore", "cov_type not fully supported",
                                SpecificationWarning)
        result = model.fit(**clusters)
    if not result.converged:
        raise RuntimeError("the logit did not converge")
    if (np.minimum(result.mu, 1 - result.mu) < SEPARATION_TOLERANCE).any():
        raise ValueError("fitted probabilities of 0 or 1 (separation): a category or cell has "
                         "no events, or only events, so the logit cannot estimate it")
    return _fit("logit", formula, result, X, rows, w, n_dropped, counts)


def _set(fit, variable, value):
    """Design matrix of the fitted rows with `variable` set to `value` in every row."""
    data = fit.data.assign(**{variable: pd.Series(value, index=fit.data.index,
                                                  dtype=fit.data[variable].dtype)})
    (X,) = patsy.build_design_matrices([fit.design_info], data, return_type="matrix")
    return np.asarray(X)


def marginal_effects(fit, variable, reference):
    """Average marginal effect of each level of the discrete `variable` against `reference`.

    For each level: the weighted mean, over the rows of the fit, of the predicted outcome with
    `variable` set to that level in every row, minus the same with it set to `reference`
    (Stata's `margins, dydx(i.variable)` after a weighted fit). The standard error is the delta
    method on the clustered covariance of the fit, holding the rows fixed. For a linear model
    it equals the coefficient of the level when `reference` is the formula's reference.

    The levels are the categories of a categorical column and 0/1 for a boolean one (pass
    `reference=False`). Results are in the outcome's units (a probability for a 0/1 outcome),
    with the t distribution of the fit.
    """
    column = fit.data[variable]
    if isinstance(column.dtype, pd.CategoricalDtype):
        levels = list(column.cat.categories)
    else:
        levels = sorted(column.unique())
    if reference not in levels:
        raise ValueError(f"`{reference}` is not a level of `{variable}`: {levels}")

    params = fit.result.params.to_numpy()
    cov = fit.result.cov_params().to_numpy()
    w = fit.weights / fit.weights.sum()

    def mean_and_gradient(value):
        X = _set(fit, variable, value)
        index = X @ params
        if fit.kind == "logit":
            p = special.expit(index)
            return w @ p, (w * p * (1 - p)) @ X
        return w @ index, w @ X

    base, base_gradient = mean_and_gradient(reference)
    df = fit.result.df_resid_inference
    t = stats.t.ppf((1 + CONFIDENCE) / 2, df)
    rows = []
    for level in [lv for lv in levels if lv != reference]:
        mean, gradient = mean_and_gradient(level)
        estimate, g = mean - base, gradient - base_gradient
        se = float(np.sqrt(g @ cov @ g))
        rows.append({"variable": variable, "level": level, "reference": reference,
                     "estimate": estimate, "std_error": se, "ci_low": estimate - t * se,
                     "ci_high": estimate + t * se,
                     "p_value": 2 * stats.t.sf(abs(estimate / se), df)})
    counts = {k: getattr(fit, k) for k in ("n_rows", "n_women", "n_events", "n_params")}
    return pd.DataFrame(rows).assign(**counts)
