"""D* materiality-boundary rule (spec section 4) and cell labeling (5/6).

D* is a DETERMINISTIC function of the frozen tuning (alpha, truncation
construction, runner-up arm, covariance/bootstrap spec) ONLY -- independent of
realized data magnitudes. This severs D* from the data (closes the M2 objection
that D* could be tuned to the observed gap). We therefore compute D* on a frozen
canonical reference configuration, NOT on the swept cells.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np
from scipy import optimize

from wc_akm import akm_correct


@dataclass(frozen=True)
class DStar:
    """Frozen materiality boundary at a given alpha. Immutable."""

    alpha: float
    d_star: float
    reference_naive_lead: float
    corrected_lead_floor: float


# Canonical reference for D* (frozen): a two-cluster, modest-N configuration
# whose ONLY role is to define the deterministic floor at the materiality point.
# Spec 4: D* depends on tuning + covariance spec, NOT on the swept data cell.
_REF_N = 20
_REF_SIGMA_EFF = 1.0
_REF_RHO_HIGH = 0.6
_REF_RHO_LOW = 0.1


def _reference_sigma() -> np.ndarray:
    """Frozen reference covariance for the D* construction (two equal clusters)."""
    n = _REF_N
    cluster = np.array([0 if i < n // 2 else 1 for i in range(n)])
    same = cluster[:, None] == cluster[None, :]
    r = np.where(same, _REF_RHO_HIGH + _REF_RHO_LOW, _REF_RHO_LOW)
    np.fill_diagonal(r, 1.0)
    return (_REF_SIGMA_EFF ** 2) * r


def compute_d_star(alpha: float) -> DStar:
    """D* at the exact point of materiality loss (spec 4), corrected (A4).

    The materiality knife-edge is the gap g* (in sd units) at which the
    CONDITIONAL LEAD interval lower bound (lead_ci_low, from the corrected
    contrast estimator) just touches zero -- the exact point at which the
    correction stops certifying a materially positive lead theta_w - theta_r.
    Below g* the conditional lead CI includes zero (lead not materially
    preserved); above g* it clears. At g*, D* = 1 - corrected_lead / naive_lead.

    This uses the corrected lead-contrast estimator (no hardcoded runner-up
    upper bound of 0, no winner-marginal s_ww scale) and depends ONLY on the
    frozen tuning (alpha, one-sided argmax truncation, contrast construction)
    and the frozen reference covariance -- so re-running it for any data cell
    yields the same D* (M-g constancy check, spec 4 pre-registered property).
    """
    if not (0.0 < alpha < 1.0):
        raise ValueError(f"alpha in (0,1) required, got {alpha}")
    sigma = _reference_sigma()
    n = sigma.shape[0]
    sd = float(np.sqrt(sigma[0, 0]))

    def lead_ci_low_at(g: float) -> float:
        # Frozen reference vector: winner at gap g*sd above a flat field at 0,
        # so the runner-up estimate is the next-highest field member (level 0).
        x = np.zeros(n)
        x[0] = g * sd
        x[1:] = -np.arange(n - 1, dtype=float) * (1e-6 * sd)  # break exact ties
        res = akm_correct(x, sigma, alpha=alpha, symmetric_runnerup=False)
        if res.undefined or not np.isfinite(res.lead_ci_low):
            return -1.0e6  # unbounded / undefined -> deep below zero (overlap)
        return float(res.lead_ci_low)

    # Bracket: small gap -> conditional lead CI lower bound below 0 (lead not
    # certified); large gap -> above 0. Root = g* (materiality knife-edge).
    g_lo, g_hi = 0.05, 60.0
    f_lo, f_hi = lead_ci_low_at(g_lo), lead_ci_low_at(g_hi)
    if np.sign(f_lo) == np.sign(f_hi):
        raise RuntimeError(
            f"D* bracket failed (f_lo={f_lo}, f_hi={f_hi}) -> tuning broken")
    g_star = float(optimize.brentq(lead_ci_low_at, g_lo, g_hi,
                                   xtol=1e-8, maxiter=200))

    x = np.zeros(n)
    x[0] = g_star * sd
    x[1:] = -np.arange(n - 1, dtype=float) * (1e-6 * sd)
    res = akm_correct(x, sigma, alpha=alpha, symmetric_runnerup=False)
    if res.undefined or res.naive_lead <= 0:
        raise RuntimeError("D* reference construction degenerate; tuning broken")
    floor = max(0.0, float(res.corrected_lead))
    d_star = float(1.0 - floor / res.naive_lead)
    return DStar(
        alpha=alpha,
        d_star=d_star,
        reference_naive_lead=res.naive_lead,
        corrected_lead_floor=floor,
    )


def label_cell(
    informative_rate: float,
    well_defined_rate: float,
    d_gt0_rate: float,
    kappa_post: float,
    p_sel: float,
    from_config,
    contrast_collapse_rate: float = 0.0,
) -> str:
    """Assign the M-f label with the spec precedence (5):
    ILL-CONDITIONED > CONTRAST-COLLAPSE > SELECTION-DEGENERATE > UNDEFINED >
    D->0 > MAGNITUDE-INFORMATIVE.

    CONTRAST-COLLAPSE (corrects red-team A2): when the lead contrast variance
    collapses on most draws (winner/runner-up near-collinear), the LEAD ESTIMAND
    IS UNDEFINED -- this is reported explicitly and ranked above
    SELECTION-DEGENERATE so a near-collinear top pair cannot be mislabelled as a
    finite-D regime.
    """
    if kappa_post > from_config.ILL_COND_KAPPA_POST_SHRINK or not np.isfinite(kappa_post):
        return "ILL-CONDITIONED"
    if contrast_collapse_rate >= 0.5:
        return "CONTRAST-COLLAPSE (lead undefined)"
    if p_sel < from_config.P_SEL_LOW or p_sel > from_config.P_SEL_HIGH:
        return "SELECTION-DEGENERATE"
    if well_defined_rate < 0.5:
        return "UNDEFINED/near-tie"
    if d_gt0_rate < 0.5:
        return "D->0 (clear-#1)"
    if informative_rate >= from_config.INFORMATIVE_RATE_THRESHOLD:
        return "MAGNITUDE-INFORMATIVE"
    # D>0 on most draws but the winner's conditional interval does not exclude
    # the runner-up often enough -> the correction exists but is not magnitude-
    # viable: a near-tie / not-separable regime (MEASUREMENT-required).
    return "UNDEFINED/near-tie"


def is_magnitude_informative(
    label: str, informative_rate: float, d_point: float, d_low: float,
    threshold: float,
) -> bool:
    """Spec 6.1 region rule: INFORMATIVE rate >= threshold AND D lower-interval
    keeps D>0 AND label == MAGNITUDE-INFORMATIVE."""
    return (
        label == "MAGNITUDE-INFORMATIVE"
        and informative_rate >= threshold
        and np.isfinite(d_low)
        and d_low > 0.0
    )


__all__ = ["DStar", "compute_d_star", "label_cell", "is_magnitude_informative"]
