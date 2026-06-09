"""Configuration schema and validation for the winner's-curse pre-data simulation.

Pre-data, SYNTHETIC ONLY. No real leaderboard data is read. All numeric
parameters live here (no hardcoded magic numbers in the estimator code).

Domain: post-selection inference for the top-ranked model on a public
benchmark leaderboard. Author self-reference limited to "engineer in a
regulated industrial sector". No employer / division / geography named.
"""

from __future__ import annotations

from dataclasses import dataclass, field, replace
from typing import Mapping, Sequence

# --- Frozen estimator / spec constants (spec sections 3, 4) ---
ILL_COND_KAPPA_PREREG = 1.0e10  # hard ill-conditioned flag on Sigma_hat (3.1)
ILL_COND_KAPPA_POST_SHRINK = 1.0e8  # well-posedness guard after shrinkage (3.5a)
P_SEL_LOW = 0.02  # selection-degenerate lower band (3.4)
P_SEL_HIGH = 0.98  # selection-degenerate upper band (3.4)
INFORMATIVE_RATE_THRESHOLD = 0.80  # magnitude-informative region rule (6.1)
TRUNC_TOL = 1.0e-9  # degenerate-truncation tolerance (3.5b)
CDF_INVERT_TOL = 1.0e-8  # median-unbiased / CI solver tolerance (2.2)
INFINITE_BOUND = 1.0e12  # treat |bound| beyond this as one-sided unbounded (3.5c)
D_STABLE_ABS_MAX = 5.0  # |D| beyond this = near-tie unstable shrinkage (3.5b/c)
# Contrast-conditioning guard (corrects red-team A2): the lead contrast
# eta = X_w - X_r has variance c'Sigma c = s_ww + s_rr - 2 s_wr. When the winner
# and runner-up are near-collinear (same merge family) c'Sigma c -> 0 even though
# the matrix kappa_post passes its own guard, so the truncation slopes
# coef = cov/c_var blow up and any reported D is numerically meaningless. We
# require the contrast variance to be a non-trivial fraction of the larger
# marginal variance; below this the LEAD ESTIMAND IS UNDEFINED (not D~0).
CONTRAST_VAR_RATIO_MIN = 1.0e-3  # min c'Sigma c / max(s_ww, s_rr)
# Maximum |truncation slope| coef = cov(eta, X_w - X_j)/c_var before the
# polyhedral construction is treated as numerically degenerate (A2).
CONTRAST_COEF_MAX = 1.0e6


@dataclass(frozen=True)
class GridSpec:
    """Full-factorial grid axes (spec 1.5). Immutable."""

    delta_over_sigma: Sequence[float] = (0.0, 0.25, 0.5, 1.0, 2.0, 4.0, 8.0)
    n_models: Sequence[int] = (10, 50, 200, 1000, 4500)
    rho_high: Sequence[float] = (0.3, 0.6, 0.9, 0.99)
    rho_low: Sequence[float] = (0.0, 0.1, 0.3)
    clusters_rule: Sequence[str] = ("n_over_2", "n_over_10", "n_over_50", "five")
    k_items: Sequence[int] = (198, 541, 756, 1324, 5759, 12032)
    k_aggregate: int = 20610  # weighted item total headline cell (1.4)
    p_accuracy: Sequence[float] = (0.4, 0.6, 0.8)


@dataclass(frozen=True)
class RunSpec:
    """Replication / cost / freeze parameters. Immutable."""

    r_mc: int = 2000  # Monte-Carlo draws per cell (1.5)
    b_bootstrap: int = 1000  # block-bootstrap resamples for Sigma_hat (3.2)
    alpha_levels: Sequence[float] = (0.05, 0.10)  # frozen CI levels (2.2)
    seeds: Sequence[int] = (101, 202, 303, 404, 505)  # >= 5 seeds (gate d)
    sigma_eff_default: float = 1.4  # per-model std of the mean (1.1)
    p_default: float = 0.6  # default accuracy band (1.4)
    mu_top: float = 0.0  # WLOG; D is location-invariant (1.1)
    s_tail: float = 1.0  # exponential tail spacing scale (1.1)
    cost_cap_cells: int = 220  # Latin-hypercube interior sub-sample cap (1.5)
    lw_target: str = "constant_correlation"  # Ledoit-Wolf target (3.3)


# --- Named anchor + stress cells (spec 6.3, cost guard 8) ---
# Real-leaderboard surrogate anchor neighbourhood + four named stress cells.
ANCHOR_CELLS: Sequence[Mapping[str, object]] = (
    # Real-leaderboard anchor: N=4500, high rho, K=aggregate, clear-#1 gap.
    {"delta_over_sigma": 2.0, "n_models": 4500, "rho_high": 0.9,
     "rho_low": 0.1, "clusters_rule": "five", "k_items": 20610, "p_accuracy": 0.6,
     "tag": "ANCHOR_rho090"},
    {"delta_over_sigma": 2.0, "n_models": 4500, "rho_high": 0.99,
     "rho_low": 0.01, "clusters_rule": "five", "k_items": 20610, "p_accuracy": 0.6,
     "tag": "ANCHOR_rho099"},
    {"delta_over_sigma": 4.0, "n_models": 4500, "rho_high": 0.9,
     "rho_low": 0.1, "clusters_rule": "five", "k_items": 20610, "p_accuracy": 0.6,
     "tag": "ANCHOR_gap4"},
    # Stress cell: exact tie (FATAL-1 degenerate-low gap).
    {"delta_over_sigma": 0.0, "n_models": 200, "rho_high": 0.6,
     "rho_low": 0.1, "clusters_rule": "n_over_10", "k_items": 1324, "p_accuracy": 0.6,
     "tag": "STRESS_tie"},
    # Stress cell: near-collinear merge (FATAL-2 singularity).
    {"delta_over_sigma": 1.0, "n_models": 200, "rho_high": 0.99,
     "rho_low": 0.01, "clusters_rule": "five", "k_items": 1324, "p_accuracy": 0.6,
     "tag": "STRESS_rho099"},
    # Stress cell: real scale N=4500 at an informative-ish gap.
    {"delta_over_sigma": 1.0, "n_models": 4500, "rho_high": 0.6,
     "rho_low": 0.1, "clusters_rule": "n_over_50", "k_items": 1324, "p_accuracy": 0.6,
     "tag": "STRESS_N4500"},
    # Stress cell: largest K (drives sigma_eff down -> clear-#1).
    {"delta_over_sigma": 1.0, "n_models": 200, "rho_high": 0.6,
     "rho_low": 0.1, "clusters_rule": "n_over_10", "k_items": 12032, "p_accuracy": 0.6,
     "tag": "STRESS_K12032"},
)


def resolve_clusters(rule: str, n_models: int) -> int:
    """Map a cluster rule to an integer count (spec 1.5). Pure, validated."""
    if not isinstance(n_models, int) or n_models < 2:
        raise ValueError(f"n_models must be int >= 2, got {n_models!r}")
    mapping = {
        "n_over_2": max(2, n_models // 2),
        "n_over_10": max(2, n_models // 10),
        "n_over_50": max(2, n_models // 50),
        "five": min(5, n_models),
    }
    if rule not in mapping:
        raise ValueError(f"unknown cluster rule {rule!r}; allowed {sorted(mapping)}")
    return int(mapping[rule])


def validate_cell(cell: Mapping[str, object]) -> Mapping[str, object]:
    """Validate a single grid cell against the schema. Returns it unchanged.

    Raises ValueError on any malformed field so we never run an invalid cell.
    """
    required = {
        "delta_over_sigma": (int, float),
        "n_models": int,
        "rho_high": (int, float),
        "rho_low": (int, float),
        "clusters_rule": str,
        "k_items": int,
        "p_accuracy": (int, float),
    }
    for key, types in required.items():
        if key not in cell:
            raise ValueError(f"cell missing required key {key!r}: {cell!r}")
        if not isinstance(cell[key], types):
            raise ValueError(f"cell[{key!r}] wrong type: {cell[key]!r}")

    rho_high = float(cell["rho_high"])
    rho_low = float(cell["rho_low"])
    if not (0.0 <= rho_high < 1.0):
        raise ValueError(f"rho_high out of [0,1): {rho_high}")
    if not (0.0 <= rho_low < 1.0):
        raise ValueError(f"rho_low out of [0,1): {rho_low}")
    # rho_high + rho_low == 1 is allowed (zero idiosyncratic loading = the
    # near-collinear-merge FATAL-2 stress regime); a tiny residual floor is
    # injected at build time. Strictly > 1 is invalid.
    if rho_high + rho_low > 1.0 + 1e-12:
        raise ValueError(
            f"rho_high+rho_low must be <=1 for PSD factor model: "
            f"{rho_high}+{rho_low}={rho_high + rho_low}"
        )
    if float(cell["delta_over_sigma"]) < 0.0:
        raise ValueError("delta_over_sigma must be >= 0")
    if int(cell["k_items"]) < 1:
        raise ValueError("k_items must be >= 1")
    p = float(cell["p_accuracy"])
    if not (0.0 < p < 1.0):
        raise ValueError(f"p_accuracy out of (0,1): {p}")
    # Confirm the cluster rule resolves.
    resolve_clusters(str(cell["clusters_rule"]), int(cell["n_models"]))
    return cell


def default_grid() -> GridSpec:
    return GridSpec()


def default_run() -> RunSpec:
    return RunSpec()


__all__ = [
    "GridSpec", "RunSpec", "GridSpec", "default_grid", "default_run",
    "resolve_clusters", "validate_cell", "ANCHOR_CELLS",
    "ILL_COND_KAPPA_PREREG", "ILL_COND_KAPPA_POST_SHRINK",
    "P_SEL_LOW", "P_SEL_HIGH", "INFORMATIVE_RATE_THRESHOLD",
    "TRUNC_TOL", "CDF_INVERT_TOL", "INFINITE_BOUND", "D_STABLE_ABS_MAX",
    "CONTRAST_VAR_RATIO_MIN", "CONTRAST_COEF_MAX", "replace", "field",
]
