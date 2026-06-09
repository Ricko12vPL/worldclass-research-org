"""AKM 'Inference on Winners' conditional / median-unbiased estimator for the
winner-minus-runner-up LEAD (Andrews-Kitagawa-McCloskey, NBER w25456 / QJE
2024).

Estimand: the true lead theta_w - theta_r between the selected winner and the
runner-up. Statistic: the contrast eta = c'X = X_w - X_r with variance
c'Sigma c = s_ww + s_rr - 2 s_wr. The one-sided argmax selection event
{X_w >= X_j for all j} is projected onto the contrast direction c (Lee et al.
2016 polyhedral lemma / AKM hybrid): conditioning on the nuisance component of X
orthogonal to eta, the event maps to a 1-D truncation interval [L, U] for eta,
so eta | (selection, nuisance) ~ TruncatedNormal(theta_w - theta_r, c'Sigma c,
[L, U]). The median-unbiased lead inverts the truncated-normal CDF at 1/2; the
conditional CI inverts at alpha/2, 1-alpha/2.

This corrects the earlier estimator (red-team A1): the correction now operates
on the contrast eta with variance c'Sigma c and yields a corrected LEAD
directly -- the runner-up is NOT left uncorrected and the winner's marginal
variance s_ww is NOT used as the truncation scale.

Comprehensive error handling: infinite / empty / degenerate truncation ->
labelled UNDEFINED, never crash (spec 3.5).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
from scipy import optimize
from scipy.special import log_ndtr, ndtr

from wc_config import (
    CDF_INVERT_TOL, CONTRAST_COEF_MAX, CONTRAST_VAR_RATIO_MIN, INFINITE_BOUND,
    TRUNC_TOL,
)


@dataclass(frozen=True)
class AkmResult:
    """One AKM lead-correction result. Immutable.

    All point/interval quantities are in LEAD units (theta_w - theta_r).
    undefined=True means a well-posedness guard tripped (3.5); point/interval
    fields are then NaN and the cell feeds the MEASUREMENT region.
    """

    naive_lead: float            # X_w - X_r
    corrected_lead: float        # median-unbiased estimate of theta_w - theta_r
    d_value: float               # 1 - corrected_lead / naive_lead
    lead_ci_low: float           # conditional CI lower bound on the lead
    lead_ci_high: float          # conditional CI upper bound on the lead
    contrast_sd: float           # sqrt(c'Sigma c)
    trunc_low: float             # L for the contrast eta
    trunc_high: float            # U for the contrast eta
    undefined: bool
    reason: str


def _log_diff_ndtr(z_hi: float, z_lo: float) -> float:
    """log( Phi(z_hi) - Phi(z_lo) ) for z_hi >= z_lo, numerically stable.

    Uses the log-CDF and a log1p(-exp(.)) difference so that the clear-winner
    regime (both tails saturated) does not cancel to zero. Returns -inf when the
    mass underflows to zero.
    """
    if z_hi <= z_lo:
        return -np.inf
    if z_hi <= 0.0:
        lhi = float(log_ndtr(z_hi))
        llo = float(log_ndtr(z_lo))
        return float(lhi + np.log1p(-np.exp(llo - lhi)))
    if z_lo >= 0.0:
        lhi = float(log_ndtr(-z_lo))   # log SF(z_lo)
        llo = float(log_ndtr(-z_hi))   # log SF(z_hi)
        return float(lhi + np.log1p(-np.exp(llo - lhi)))
    val = float(ndtr(z_hi) - ndtr(z_lo))
    return np.log(val) if val > 0 else -np.inf


def _truncated_normal_cdf(x: float, mu: float, sigma: float, a: float, b: float) -> float:
    """CDF of N(mu, sigma^2) truncated to [a, b], evaluated at x. Monotone in x.

    Stable in the one-sided near-unbounded (clear-winner) regime via the
    scipy.special primitives (ndtr / log_ndtr), avoiding scipy.stats overhead in
    the brentq loop.
    """
    if sigma <= 0:
        raise ValueError("sigma must be > 0")
    za = (a - mu) / sigma
    zb = (b - mu) / sigma
    if not (zb > za):
        return np.nan
    zx = (float(np.clip(x, a, b)) - mu) / sigma
    log_den = _log_diff_ndtr(zb, za)
    log_num = _log_diff_ndtr(zx, za)
    if not np.isfinite(log_den):
        return np.nan
    if not np.isfinite(log_num):
        return 0.0
    return float(np.exp(log_num - log_den))


def _invert_for_theta(
    obs: float, sigma: float, a: float, b: float, q: float
) -> Optional[float]:
    """Solve for theta with F_TN(obs; theta, sigma, [a,b]) = q.

    The truncated-normal CDF is monotone DECREASING in theta at fixed obs, so a
    unique root exists when obs lies strictly interior to (a, b). Returns None if
    no bracketed root (one-sided unbounded -> +-inf correction).
    """
    def g(theta: float) -> float:
        val = _truncated_normal_cdf(obs, theta, sigma, a, b)
        if np.isnan(val):
            return np.nan
        return val - q

    span = max(abs(obs), 1.0)
    lo = obs - 60.0 * sigma - 10.0 * span
    hi = obs + 60.0 * sigma + 10.0 * span
    glo = g(lo)
    ghi = g(hi)
    if np.isnan(glo) or np.isnan(ghi):
        return None
    if glo == 0.0:
        return float(lo)
    if ghi == 0.0:
        return float(hi)
    if np.sign(glo) == np.sign(ghi):
        return None
    try:
        root = optimize.brentq(g, lo, hi, xtol=CDF_INVERT_TOL, maxiter=200)
    except (ValueError, RuntimeError):
        return None
    return float(root)


def _contrast_truncation(
    x: np.ndarray, sigma_mat: np.ndarray, w: int, r: int, c_var: float
) -> tuple[float, float]:
    """Truncation interval [L, U] for the LEAD contrast eta = X_w - X_r under the
    one-sided argmax selection event {X_w >= X_j for all j != w}.

    AKM / Lee-et-al polyhedral construction along the contrast direction
    c = e_w - e_r. Decompose every competitor estimate X_j into the part
    explained by eta plus an orthogonal nuisance Z_j fixed by conditioning:

        cov(eta, X_w - X_j) = c' Sigma (e_w - e_j),
        the residual Z_j = (X_w - X_j) - (cov / c_var) * eta is independent of
        eta, and the binding constraint X_w >= X_j is
            (cov/c_var) * eta >= -Z_j   (with sign handled per coefficient).

    Collecting all j != w gives a lower bound (positive coefficients) and upper
    bound (negative coefficients) on eta. j = r is excluded (it defines eta);
    the X_w >= X_r constraint is eta >= 0, folded in as a lower bound.
    Vectorized over competitors.
    """
    n = x.shape[0]
    if c_var <= 0:
        return (np.nan, np.nan)
    sig = np.asarray(sigma_mat, dtype=float)
    # c = e_w - e_r ; cov(eta, X_w - X_j) = (Sigma[w,:]-Sigma[r,:]) (e_w - e_j)
    #   = (Sigma[w,w]-Sigma[r,w]) - (Sigma[w,j]-Sigma[r,j]).
    s_w = sig[w, :]
    s_r = sig[r, :]
    cov_eta_dwj = (s_w[w] - s_r[w]) - (s_w - s_r)  # length n, j-indexed
    coef = cov_eta_dwj / c_var                      # slope of (X_w - X_j) on eta
    # A2 guard: when c_var -> 0 (winner/runner-up near-collinear) the slopes
    # explode and the polyhedral bounds are numerical garbage; refuse to report
    # a finite D from a degenerate contrast (NaN -> labelled UNDEFINED upstream).
    mask_all = np.ones(n, dtype=bool)
    mask_all[w] = False
    if coef[mask_all].size and float(np.max(np.abs(coef[mask_all]))) > CONTRAST_COEF_MAX:
        return (np.nan, np.nan)
    xw = float(x[w])
    d_wj = xw - x.astype(float)                      # observed X_w - X_j
    z_j = d_wj - coef * (xw - float(x[r]))           # nuisance residual

    # Constraint X_w >= X_j  <=>  d_wj >= 0  <=>  coef*eta + z_j >= 0.
    # For coef > 0: eta >= -z_j/coef (lower bound).
    # For coef < 0: eta <= -z_j/coef (upper bound).
    # For coef ~ 0: constraint is z_j >= 0 (feasibility check, no eta bound).
    mask = np.ones(n, dtype=bool)
    mask[w] = False  # winner is not its own competitor
    coef_c = coef[mask]
    z_c = z_j[mask]

    degenerate = np.abs(coef_c) < TRUNC_TOL
    if np.any(degenerate & (z_c < -TRUNC_TOL)):
        return (np.nan, np.nan)  # infeasible degenerate constraint -> empty
    active = ~degenerate
    coef_a = coef_c[active]
    bound_a = -z_c[active] / coef_a

    lo = 0.0  # X_w >= X_r enforces eta >= 0 (the runner-up constraint)
    hi = np.inf
    pos = coef_a > 0
    if np.any(pos):
        lo = max(lo, float(np.max(bound_a[pos])))
    if np.any(~pos):
        hi = float(np.min(bound_a[~pos]))
    return (lo, hi)


def _undefined(
    naive_lead: float, reason: str, *, contrast_sd: float = float("nan"),
    trunc_low: float = float("nan"), trunc_high: float = float("nan"),
    ci_low: float = float("nan"), ci_high: float = float("nan"),
) -> AkmResult:
    """Construct an UNDEFINED result with NaN point fields (spec 3.5)."""
    nan = float("nan")
    return AkmResult(
        naive_lead=naive_lead, corrected_lead=nan, d_value=nan,
        lead_ci_low=ci_low, lead_ci_high=ci_high, contrast_sd=contrast_sd,
        trunc_low=trunc_low, trunc_high=trunc_high, undefined=True, reason=reason,
    )


def akm_correct(
    x: np.ndarray, sigma_mat: np.ndarray, alpha: float,
    symmetric_runnerup: bool = False,
) -> AkmResult:
    """Full AKM conditional/median-unbiased correction of the LEAD (spec 2).

    The correction is applied to the contrast eta = X_w - X_r with variance
    c'Sigma c; both winner and runner-up enter the contrast, so neither is left
    uncorrected (corrects red-team A1). `symmetric_runnerup` is retained as a
    sensitivity flag (currently the contrast already treats both arms jointly,
    so it is a no-op kept for interface stability and pre-registration of the
    tuning surface). Returns an immutable AkmResult; ill-posed conditions return
    undefined=True (never raises for truncation pathologies).
    """
    if not (0.0 < alpha < 1.0):
        raise ValueError(f"alpha must be in (0,1), got {alpha}")
    x = np.asarray(x, dtype=float)
    n = x.shape[0]
    if n < 2:
        raise ValueError("need at least 2 models")
    sigma_mat = np.asarray(sigma_mat, dtype=float)
    if sigma_mat.shape != (n, n):
        raise ValueError("sigma_mat shape mismatch")

    order = np.argsort(x)[::-1]
    w = int(order[0])
    r = int(order[1])
    naive_lead = float(x[w] - x[r])
    if naive_lead <= 0.0:
        return _undefined(naive_lead, "exact_tie_naive_lead<=0")

    s_ww = float(sigma_mat[w, w])
    s_rr = float(sigma_mat[r, r])
    s_wr = float(sigma_mat[w, r])
    c_var = s_ww + s_rr - 2.0 * s_wr  # Var(X_w - X_r) = c'Sigma c
    if c_var <= 0 or s_ww <= 0 or s_rr <= 0:
        return _undefined(naive_lead, "nonpositive_contrast_variance")
    # A2 contrast-conditioning guard: a tiny c'Sigma c relative to the marginal
    # scale means the winner and runner-up are near-collinear, so the LEAD
    # contrast is (near-)deterministic and AKM cannot define a correction on it.
    # This is the contrast analogue of the matrix kappa guard the red-team noted
    # was missing -- the estimand is UNDEFINED, NOT D~0.
    marginal_scale = max(s_ww, s_rr)
    if c_var < CONTRAST_VAR_RATIO_MIN * marginal_scale:
        return _undefined(naive_lead, "contrast_variance_collapse_near_collinear",
                          contrast_sd=float(np.sqrt(c_var)))
    contrast_sd = float(np.sqrt(c_var))

    lo, hi = _contrast_truncation(x, sigma_mat, w, r, c_var)
    if np.isnan(lo) or np.isnan(hi):
        return _undefined(naive_lead, "empty_or_degenerate_truncation",
                          contrast_sd=contrast_sd, trunc_low=lo, trunc_high=hi)
    if hi - lo <= TRUNC_TOL:
        return _undefined(naive_lead, "degenerate_truncation_width",
                          contrast_sd=contrast_sd, trunc_low=lo, trunc_high=hi)

    obs_eta = naive_lead  # realized contrast = observed naive lead
    a = lo if np.isfinite(lo) else obs_eta - INFINITE_BOUND
    b = hi if np.isfinite(hi) else obs_eta + INFINITE_BOUND
    if not (a - TRUNC_TOL <= obs_eta <= b + TRUNC_TOL):
        return _undefined(naive_lead, "observed_outside_truncation",
                          contrast_sd=contrast_sd, trunc_low=lo, trunc_high=hi)

    theta_med = _invert_for_theta(obs_eta, contrast_sd, a, b, 0.5)
    ci_low = _invert_for_theta(obs_eta, contrast_sd, a, b, 1.0 - alpha / 2.0)
    ci_high = _invert_for_theta(obs_eta, contrast_sd, a, b, alpha / 2.0)
    if theta_med is None:
        return _undefined(naive_lead, "median_unbiased_unbounded",
                          contrast_sd=contrast_sd, trunc_low=lo, trunc_high=hi)
    if ci_low is None or ci_high is None:
        ci_low_v = ci_low if ci_low is not None else -np.inf
        ci_high_v = ci_high if ci_high is not None else np.inf
        if abs(ci_low_v) >= INFINITE_BOUND or abs(ci_high_v) >= INFINITE_BOUND:
            return _undefined(
                naive_lead, "conditional_interval_one_sided_unbounded",
                contrast_sd=contrast_sd, trunc_low=lo, trunc_high=hi,
                ci_low=ci_low_v, ci_high=ci_high_v)

    corrected_lead = float(theta_med)  # already the corrected LEAD theta_w-theta_r
    d_value = float(1.0 - corrected_lead / naive_lead)
    return AkmResult(
        naive_lead=naive_lead,
        corrected_lead=corrected_lead,
        d_value=d_value,
        lead_ci_low=float(ci_low),
        lead_ci_high=float(ci_high),
        contrast_sd=contrast_sd,
        trunc_low=float(lo),
        trunc_high=float(hi),
        undefined=False,
        reason="ok",
    )


__all__ = ["AkmResult", "akm_correct"]
