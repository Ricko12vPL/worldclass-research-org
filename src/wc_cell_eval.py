"""Per-cell Monte-Carlo evaluation: computes spec metrics for one grid cell at
one seed, each with a Monte-Carlo interval (Rule 4: no number without an
interval).

THREE arms are run per cell to separate three distinct effects (corrects
red-team A1 + A3):
  - ORACLE arm (the intrinsicness test): X is drawn from the TRUE population
    factor covariance Sigma AND AKM is fed that SAME true Sigma. This is the
    only arm that is BOTH correctly-specified AND uses the true factor Sigma, so
    it isolates what AKM does when the covariance is KNOWN EXACTLY. Any
    near-zero / undefined behaviour here is intrinsic to the estimator+regime,
    not a covariance-estimation artifact. (This is the arm the red-team
    required.)
  - MATCHED arm: X is drawn from the SAME LW-shrunk block-bootstrap covariance
    AKM is given (sigma_tilde). Reported for comparison only; it shares the
    rank-deficient-then-shrunk matrix on both sides, so it CANNOT by itself
    establish intrinsicness (the red-team's A1 objection). It is retained purely
    as a diagnostic of self-consistency of the estimated pipeline.
  - MISSPECIFIED arm: X is drawn from the population Sigma while AKM runs on the
    estimated sigma_tilde. This is the pipeline-realistic behaviour (Sigma is
    estimated, not known).

The headline fields mirror the ORACLE arm so the intrinsicness claim rests on
the correctly-specified-and-true-Sigma arm.

The post-shrinkage condition number is the MEASURED kappa of the dense
sigma_tilde AKM actually consumes (A2 matrix guard) AND the contrast-variance
collapse is now caught inside AKM (A2 contrast guard) so a near-collinear
winner/runner-up is recorded as UNDEFINED, never as a finite D~0.

The Ledoit-Wolf intensity is the analytical LW(2004) constant-correlation
optimum computed from the bootstrap-mean observations (corrects A5).

Immutable result dataclass; comprehensive guards so a single ill-posed draw is
recorded as UNDEFINED rather than crashing the cell.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np

import wc_config as cfg
from wc_akm import akm_correct
from wc_covariance import (
    block_bootstrap_factor, condition_diag_lowrank, condition_diag_measured,
    draw_block_means, draw_population_samples, ledoit_wolf_constant_correlation,
)
from wc_dgp import build_covariance, population_covariance
from wc_dstar import label_cell


@dataclass(frozen=True)
class ArmMetrics:
    """Metrics for one MC arm. Immutable."""

    d_point: float
    d_mc_se: float
    d_ci_low: float
    d_ci_high: float
    well_defined_rate: float
    d_gt0_rate: float
    informative_rate: float
    undefined_rate: float
    contrast_collapse_rate: float


@dataclass(frozen=True)
class CellResult:
    """Aggregated metrics for one (cell, seed). Immutable, JSON-serializable.

    Headline fields mirror the ORACLE arm (AKM under the TRUE, known Sigma) so a
    near-zero / undefined D is an intrinsic property of the estimator+regime,
    not a covariance-estimation artifact. The matched and misspecified arms are
    reported alongside as diagnostics.
    """

    tag: str
    delta_over_sigma: float
    n_models: int
    rho_high: float
    rho_low: float
    clusters_rule: str
    n_clusters: int
    k_items: int
    p_accuracy: float
    sigma_eff: float
    seed: int
    alpha: float
    r_used: int
    # Headline = ORACLE arm.
    d_point: float
    d_mc_se: float
    d_ci_low: float
    d_ci_high: float
    well_defined_rate: float
    d_gt0_rate: float
    informative_rate: float
    undefined_rate: float
    contrast_collapse_rate: float
    # Matched arm (estimated Sigma on both sides; A1 diagnostic only).
    d_point_matched: float
    well_defined_rate_matched: float
    informative_rate_matched: float
    # Misspecified arm (population draws, estimated Sigma in AKM; A3 diagnostic).
    d_point_misspec: float
    well_defined_rate_misspec: float
    informative_rate_misspec: float
    # Conditioning (kappa_post = MEASURED condition number of sigma_tilde; A2).
    kappa_pre: float
    kappa_post: float
    gamma_lw: float
    p_sel: float
    top_eig_share: float
    label: str


def _mc_interval(samples: np.ndarray) -> tuple[float, float, float, float]:
    """Point, MC standard error, and 95% MC interval for finite values."""
    finite = samples[np.isfinite(samples)]
    if finite.size == 0:
        return (np.nan, np.nan, np.nan, np.nan)
    point = float(np.mean(finite))
    if finite.size < 2:
        return (point, np.nan, np.nan, np.nan)
    se = float(np.std(finite, ddof=1) / np.sqrt(finite.size))
    return (point, se, point - 1.96 * se, point + 1.96 * se)


def _run_arm(
    samples: np.ndarray, akm_sigma: np.ndarray,
    alpha: float, target: int, symmetric_runnerup: bool,
) -> tuple[ArmMetrics, float]:
    """Run one MC arm over PRE-DRAWN samples X (r_mc x N), feeding AKM akm_sigma.
    Returns (ArmMetrics, p_sel).

    Decoupling the draw from the loop lets the oracle arm be sampled directly
    from the latent-factor model in O(r_mc * N) (no O(N^3) Cholesky), while the
    matched/misspecified arms pass Cholesky-generated draws.

    Rates are reported over ALL r_mc draws (the denominator is fixed), so a cell
    that is mostly UNDEFINED (e.g. contrast collapse in a near-collinear family)
    shows a LOW well_defined_rate and a HIGH undefined_rate -- it cannot hide as
    a finite D computed over the handful of non-degenerate draws.

    informative := D>0 AND well-defined AND the conditional LEAD CI lower bound
    is strictly positive (the corrected lead excludes zero).
    """
    r_mc = samples.shape[0]
    d_vals = np.full(r_mc, np.nan)
    well_defined = np.zeros(r_mc, dtype=bool)
    d_gt0 = np.zeros(r_mc, dtype=bool)
    informative = np.zeros(r_mc, dtype=bool)
    undefined = np.zeros(r_mc, dtype=bool)
    contrast_collapse = np.zeros(r_mc, dtype=bool)
    winner_is_target = np.zeros(r_mc, dtype=bool)

    for m in range(r_mc):
        x = samples[m]
        winner_is_target[m] = int(np.argmax(x)) == target
        res = akm_correct(x, akm_sigma, alpha=alpha,
                          symmetric_runnerup=symmetric_runnerup)
        if res.undefined:
            undefined[m] = True
            if "contrast" in res.reason or "collinear" in res.reason:
                contrast_collapse[m] = True
            continue
        if not np.isfinite(res.d_value) or abs(res.d_value) > cfg.D_STABLE_ABS_MAX:
            # An out-of-range D is itself an unstable near-tie -> count UNDEFINED,
            # never silently drop it from the denominator (no selection effect).
            undefined[m] = True
            continue
        well_defined[m] = True
        d_vals[m] = res.d_value
        if res.d_value > 0.0:
            d_gt0[m] = True
        lead_excludes_zero = (np.isfinite(res.lead_ci_low)
                              and res.lead_ci_low > 0.0)
        if d_gt0[m] and lead_excludes_zero:
            informative[m] = True

    d_point, d_se, d_lo, d_hi = _mc_interval(d_vals)
    metrics = ArmMetrics(
        d_point=d_point, d_mc_se=d_se, d_ci_low=d_lo, d_ci_high=d_hi,
        well_defined_rate=float(well_defined.mean()),
        d_gt0_rate=float(d_gt0.mean()),
        informative_rate=float(informative.mean()),
        undefined_rate=float(undefined.mean()),
        contrast_collapse_rate=float(contrast_collapse.mean()),
    )
    return metrics, float(winner_is_target.mean())


def evaluate_cell(
    cell: Mapping[str, object], seed: int, alpha: float, run: cfg.RunSpec,
    symmetric_runnerup: bool = False,
) -> CellResult:
    """Evaluate one grid cell at one seed (spec section 5), all three MC arms."""
    cfg.validate_cell(cell)
    tag = str(cell.get("tag", "grid"))
    rng = np.random.default_rng(seed)

    n_models = int(cell["n_models"])
    k_items = int(cell["k_items"])

    dgp = build_covariance(cell, rng)

    # Estimate Sigma_hat via block-bootstrap over items (Sigma is estimated, not
    # known). The low-rank factor C is the (m x n) matrix of centered bootstrap
    # means; the LW(2004) analytical intensity uses these raw observations.
    block = _subtask_block(k_items)
    block_means = draw_block_means(dgp, k_items, block, rng)
    factor = block_bootstrap_factor(block_means, run.b_bootstrap, rng)
    diag_pre = condition_diag_lowrank(factor, gamma_lw=0.0)
    sigma_tilde, _f_target, gamma = ledoit_wolf_constant_correlation(factor)
    diag_post = condition_diag_measured(sigma_tilde, gamma_lw=gamma)

    target = 0  # pre-named model whose argmax frequency = p_sel (spec 3.4)

    pop_sigma = population_covariance(dgp)

    # ORACLE arm (intrinsicness test, A1/A3): draw from the TRUE population
    # Sigma AND feed AKM the SAME true Sigma. Sampled directly from the latent-
    # factor model (matches population_covariance exactly) to avoid an O(N^3)
    # Cholesky at leaderboard scale.
    oracle_samples = draw_population_samples(dgp, run.r_mc, rng)
    oracle, p_sel = _run_arm(
        oracle_samples, pop_sigma, alpha, target, symmetric_runnerup)

    # MATCHED arm (diagnostic): draw from sigma_tilde, feed AKM sigma_tilde.
    chol_matched = _safe_cholesky(sigma_tilde)
    matched_samples = (
        dgp.theta[None, :]
        + rng.standard_normal((run.r_mc, n_models)) @ chol_matched.T)
    matched, _ = _run_arm(
        matched_samples, sigma_tilde, alpha, target, symmetric_runnerup)

    # MISSPECIFIED arm (diagnostic): draw from population Sigma, feed estimated.
    misspec_samples = draw_population_samples(dgp, run.r_mc, rng)
    misspec, _ = _run_arm(
        misspec_samples, sigma_tilde, alpha, target, symmetric_runnerup)

    label = label_cell(
        informative_rate=oracle.informative_rate,
        well_defined_rate=oracle.well_defined_rate,
        d_gt0_rate=oracle.d_gt0_rate,
        kappa_post=diag_post.kappa,
        p_sel=p_sel,
        from_config=cfg,
        contrast_collapse_rate=oracle.contrast_collapse_rate,
    )

    return CellResult(
        tag=tag,
        delta_over_sigma=float(cell["delta_over_sigma"]),
        n_models=n_models,
        rho_high=float(cell["rho_high"]),
        rho_low=float(cell["rho_low"]),
        clusters_rule=str(cell["clusters_rule"]),
        n_clusters=dgp.n_clusters,
        k_items=k_items,
        p_accuracy=float(cell["p_accuracy"]),
        sigma_eff=dgp.sigma_eff,
        seed=seed,
        alpha=alpha,
        r_used=run.r_mc,
        d_point=oracle.d_point,
        d_mc_se=oracle.d_mc_se,
        d_ci_low=oracle.d_ci_low,
        d_ci_high=oracle.d_ci_high,
        well_defined_rate=oracle.well_defined_rate,
        d_gt0_rate=oracle.d_gt0_rate,
        informative_rate=oracle.informative_rate,
        undefined_rate=oracle.undefined_rate,
        contrast_collapse_rate=oracle.contrast_collapse_rate,
        d_point_matched=matched.d_point,
        well_defined_rate_matched=matched.well_defined_rate,
        informative_rate_matched=matched.informative_rate,
        d_point_misspec=misspec.d_point,
        well_defined_rate_misspec=misspec.well_defined_rate,
        informative_rate_misspec=misspec.informative_rate,
        kappa_pre=diag_pre.kappa,
        kappa_post=diag_post.kappa,
        gamma_lw=gamma,
        p_sel=p_sel,
        top_eig_share=diag_post.top_eig_share,
        label=label,
    )


def _subtask_block(k_items: int) -> int:
    """Block length for the block-bootstrap (spec 3.2 / D2). Contiguous windows;
    ~K/target_blocks so Sigma_hat is a genuine estimate while large-N cells still
    expose rank-deficiency (n_blocks << N) -- the pre-registered E1 regime."""
    target_blocks = 120
    block = max(1, k_items // target_blocks)
    return min(k_items, block)


def _safe_cholesky(sigma: np.ndarray) -> np.ndarray:
    """Cholesky with a jitter fallback for near-singular covariance."""
    s = 0.5 * (sigma + sigma.T)
    jitter = 0.0
    base = float(np.trace(s) / s.shape[0]) if s.shape[0] else 1.0
    for _ in range(8):
        try:
            return np.linalg.cholesky(s + jitter * np.eye(s.shape[0]))
        except np.linalg.LinAlgError:
            jitter = max(jitter * 10.0, base * 1e-10)
    vals, vecs = np.linalg.eigh(s)
    vals = np.clip(vals, base * 1e-8, None)
    return vecs @ np.diag(np.sqrt(vals))


__all__ = ["CellResult", "ArmMetrics", "evaluate_cell"]
