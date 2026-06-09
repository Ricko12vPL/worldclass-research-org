"""Sampling, block-bootstrap covariance estimation, Ledoit-Wolf shrinkage,
and conditioning diagnostics.

Spec sections 1.2-1.4 (sampling) and 3 (FATAL-2 conditioning). Items are the
covariance / resampling axis ONLY; the locked estimand axis is model-level
(columns) -- the bootstrap never re-runs selection (assumption D3).
Pure functions; no in-place mutation of returned arrays.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Tuple

import numpy as np

from wc_dgp import DgpCell


@dataclass(frozen=True)
class CovDiag:
    """Conditioning diagnostics for a realized covariance. Immutable."""

    kappa: float  # condition number lambda_max / lambda_min
    log10_kappa: float
    top_eig_share: float  # variance share of the leading eigenvector
    gamma_lw: float  # Ledoit-Wolf shrinkage intensity used (0 if none)


def draw_item_scores(
    dgp: DgpCell, k_items: int, rng: np.random.Generator
) -> np.ndarray:
    """Draw a synthetic [k_items x n_models] correctness-ish score matrix via the
    latent-factor model (spec 1.2 / 1.4).

    Each item i carries a cluster factor F (per cluster), a global factor G,
    and per-(item,model) residual E. The per-item latent score is centered at
    theta (true ability) so column means are CLT-Gaussian estimates of theta.
    Returned as a continuous per-item score (Gaussian-DGP arm). The Bernoulli
    arm (S-TEST 3) lives in wc_bernoulli.
    """
    if k_items < 2:
        raise ValueError("k_items must be >= 2 for a covariance estimate")
    n = dgp.n_models
    a = dgp.loadings["a_cluster"]
    b = dgp.loadings["b_global"]
    c = dgp.loadings["c_resid"]
    n_clusters = dgp.n_clusters

    # Per-item latent factors.
    f_cluster = rng.standard_normal((k_items, n_clusters))  # cluster factors
    g_global = rng.standard_normal((k_items, 1))  # global factor
    e_resid = rng.standard_normal((k_items, n))  # idiosyncratic

    f_per_model = f_cluster[:, dgp.cluster_of]  # (k_items, n)
    # Unit-variance latent with the target correlation structure, scaled to
    # sigma_eff at the column-mean level: per-item std = sigma_eff*sqrt(k_items)
    # so the mean over k items has std sigma_eff.
    per_item_std = dgp.sigma_eff * np.sqrt(float(k_items))
    latent = a * f_per_model + b * g_global + c * e_resid
    scores = dgp.theta[None, :] + per_item_std * latent
    return scores  # (k_items, n), not mutated


def column_means(scores: np.ndarray) -> np.ndarray:
    """X = per-model mean across items (the AKM statistic, spec section 0)."""
    if scores.ndim != 2:
        raise ValueError("scores must be 2-D [items x models]")
    return scores.mean(axis=0)


def draw_population_samples(
    dgp: DgpCell, n_draws: int, rng: np.random.Generator
) -> np.ndarray:
    """Draw `n_draws` model-mean vectors X ~ N(theta, population Sigma) DIRECTLY
    from the latent-factor model, in O(n_draws * N) instead of O(N^3).

    The factor draw reproduces population_covariance exactly (within-cluster
    correlation rho_high+rho_low, cross-cluster rho_low, unit diagonal scaled by
    sigma_eff^2), so this is the ORACLE arm sampler: X is drawn from the TRUE
    population Sigma without ever forming or Cholesky-decomposing the dense
    N x N matrix. Returns an (n_draws x N) array; inputs are not mutated.
    """
    if n_draws < 1:
        raise ValueError("n_draws must be >= 1")
    n = dgp.n_models
    a = float(np.sqrt(dgp.rho_high))
    b = float(np.sqrt(dgp.rho_low))
    resid = max(1.0e-6, 1.0 - dgp.rho_high - dgp.rho_low)
    c = float(np.sqrt(resid))
    sd = dgp.sigma_eff
    f_cluster = rng.standard_normal((n_draws, dgp.n_clusters))
    g_global = rng.standard_normal((n_draws, 1))
    e_resid = rng.standard_normal((n_draws, n))
    latent = a * f_cluster[:, dgp.cluster_of] + b * g_global + c * e_resid
    return dgp.theta[None, :] + sd * latent


def draw_block_means(
    dgp: DgpCell, k_items: int, block: int, rng: np.random.Generator
) -> np.ndarray:
    """Draw per-block mean scores directly (n_blocks x n_models) without ever
    materializing the full [k_items x n_models] matrix.

    Memory- and time-efficient path for leaderboard-scale K (spec 8 cost guard).
    Each block's mean is itself Gaussian: mean over `block` items of the
    latent-factor model, centered at theta with per-block-mean std
    sigma_eff * sqrt(k_items / block). This is exactly the block-mean
    distribution implied by draw_item_scores, generated in closed form.
    """
    if block < 1:
        raise ValueError("block must be >= 1")
    n_blocks = max(1, k_items // block)
    n = dgp.n_models
    a = dgp.loadings["a_cluster"]
    b = dgp.loadings["b_global"]
    c = dgp.loadings["c_resid"]
    n_clusters = dgp.n_clusters

    # Block-mean latent factors (variance reduced by 1/block per the CLT).
    f_cluster = rng.standard_normal((n_blocks, n_clusters))
    g_global = rng.standard_normal((n_blocks, 1))
    e_resid = rng.standard_normal((n_blocks, n))
    f_per_model = f_cluster[:, dgp.cluster_of]
    latent = a * f_per_model + b * g_global + c * e_resid
    # std of a single-item latent = sigma_eff*sqrt(k_items); block-mean over
    # `block` items divides std by sqrt(block).
    block_mean_std = dgp.sigma_eff * np.sqrt(float(k_items) / float(block))
    return dgp.theta[None, :] + block_mean_std * latent


def block_bootstrap_cov_from_blocks(
    block_means: np.ndarray, b_resamples: int, rng: np.random.Generator
) -> np.ndarray:
    """Block-bootstrap covariance of the model-mean vector from precomputed
    block means (spec 3.2). Items remain the covariance axis only (D3)."""
    if b_resamples < 2:
        raise ValueError("b_resamples must be >= 2")
    n_blocks, n = block_means.shape
    means = np.empty((b_resamples, n), dtype=float)
    for bb in range(b_resamples):
        pick = rng.integers(0, n_blocks, size=n_blocks)
        means[bb] = block_means[pick].mean(axis=0)
    centered = means - means.mean(axis=0, keepdims=True)
    return (centered.T @ centered) / (b_resamples - 1)


def block_bootstrap_factor(
    block_means: np.ndarray, b_resamples: int, rng: np.random.Generator
) -> np.ndarray:
    """Return the centered bootstrap-mean factor C (b_resamples x n).

    Sigma_hat = C^T C / (b_resamples - 1). Carrying C lets the extreme
    eigenvalues of the (rank <= b_resamples) Sigma_hat be computed from the
    small b x b Gram matrix C C^T -- O(b^2 n) instead of O(n^3) -- which makes
    leaderboard-scale N tractable (spec 8 cost guard). No mutation of inputs.
    """
    if b_resamples < 2:
        raise ValueError("b_resamples must be >= 2")
    n_blocks, n = block_means.shape
    means = np.empty((b_resamples, n), dtype=float)
    for bb in range(b_resamples):
        pick = rng.integers(0, n_blocks, size=n_blocks)
        means[bb] = block_means[pick].mean(axis=0)
    centered = means - means.mean(axis=0, keepdims=True)
    return centered


def cov_extreme_eigs_lowrank(factor: np.ndarray) -> tuple[float, float, float, int]:
    """Extreme eigenvalues of Sigma_hat = C^T C / (m-1) from the m x m Gram.

    Returns (lambda_max, lambda_min_nonzero, trace, rank_upper_bound). The
    full Sigma_hat is n x n with rank <= m (m = #bootstrap resamples); its
    nonzero spectrum equals that of the m x m Gram matrix C C^T / (m-1).
    """
    c = np.asarray(factor, dtype=float)
    m, n = c.shape
    if m < 2:
        raise ValueError("need >= 2 bootstrap resamples")
    gram = (c @ c.T) / (m - 1)  # m x m, tiny
    eig = np.linalg.eigvalsh(0.5 * (gram + gram.T))
    eig = np.clip(eig, 0.0, None)
    lam_max = float(eig[-1])
    pos = eig[eig > lam_max * 1e-14] if lam_max > 0 else eig[eig > 0]
    lam_min_nonzero = float(pos[0]) if pos.size else 0.0
    trace = float(np.einsum("ij,ij->", c, c) / (m - 1))
    rank_ub = min(m, n)
    return lam_max, lam_min_nonzero, trace, rank_ub


def block_bootstrap_cov(
    scores: np.ndarray, b_resamples: int, block_subtask_k: int,
    rng: np.random.Generator,
) -> np.ndarray:
    """Block-bootstrap covariance of the model-mean vector over items (spec 3.2).

    Items are resampled in blocks (block = subtask of size block_subtask_k);
    each resample yields a model-mean vector; Sigma_hat = cov of those vectors.
    This estimates Cov(X), never re-runs the argmax (assumption D3).
    """
    if b_resamples < 2:
        raise ValueError("b_resamples must be >= 2")
    k_items, n = scores.shape
    block = max(1, min(block_subtask_k, k_items))
    n_blocks = max(1, k_items // block)

    # Precompute per-block means once (disjoint contiguous blocks): O(K*N).
    usable = n_blocks * block
    block_means = scores[:usable].reshape(n_blocks, block, n).mean(axis=1)

    # Each bootstrap resample = average of n_blocks block-means sampled with
    # replacement: O(n_blocks*N) per resample instead of O(K*N).
    means = np.empty((b_resamples, n), dtype=float)
    for b in range(b_resamples):
        pick = rng.integers(0, n_blocks, size=n_blocks)
        means[b] = block_means[pick].mean(axis=0)

    # Covariance of the bootstrap distribution of the mean estimator.
    centered = means - means.mean(axis=0, keepdims=True)
    sigma_hat = (centered.T @ centered) / (b_resamples - 1)
    return sigma_hat


def ledoit_wolf_constant_correlation(
    observations: np.ndarray,
) -> Tuple[np.ndarray, np.ndarray, float]:
    """Ledoit & Wolf (2004) analytical optimal shrinkage toward the constant-
    correlation target, computed from the raw observation matrix (corrects
    red-team A5: the prior gamma was an ad-hoc dispersion proxy, NOT the LW
    analytical optimum).

    Implements the exact pi / rho / gamma estimators of Ledoit & Wolf (2004),
    "Honey, I Shrunk the Sample Covariance Matrix", JPM 30(4), eqs. (A.1)-(A.6):

      gamma* = (pi_hat - rho_hat) / kappa_hat,   kappa_hat = ||S - F||_F^2,
      pi_hat  = sum_ij AsyVar(sqrt(T) s_ij)      (fourth-moment dispersion),
      rho_hat = sum_i pi_ii + rbar * sum_{i!=j} (sd_j/sd_i) * theta-cross terms.

    `observations` is the (T x n) matrix of the T draws whose sample covariance
    is S = X_c^T X_c / T (here T = #bootstrap resamples, n = #models). Returns
    (Sigma_tilde, F_target, gamma). gamma is clipped to [0, 1].
    """
    obs = np.asarray(observations, dtype=float)
    if obs.ndim != 2:
        raise ValueError("observations must be 2-D (T x n)")
    t, n = obs.shape
    if t < 2:
        raise ValueError("need >= 2 observations for LW shrinkage")
    x = obs - obs.mean(axis=0, keepdims=True)         # centered (T x n)
    s = (x.T @ x) / t                                 # MLE sample cov (LW use 1/T)
    var = np.diag(s).copy()
    var = np.where(var <= 0, 1e-12, var)
    sd = np.sqrt(var)

    # Constant-correlation target F (Ledoit-Wolf 2004, sec 3.3).
    denom = np.outer(sd, sd)
    denom = np.where(denom <= 0, 1e-12, denom)
    corr = s / denom
    off_mask = ~np.eye(n, dtype=bool)
    rbar = float(corr[off_mask].mean()) if n > 1 else 0.0
    f = rbar * np.outer(sd, sd)
    np.fill_diagonal(f, var)

    # pi_hat: sum over (i,j) of AsyVar(sqrt(T) s_ij) (eq. A.1).
    x2 = x * x                                         # (T x n)
    pi_mat = (x2.T @ x2) / t - s * s                   # per-entry asy. var
    pi_hat = float(pi_mat.sum())

    # rho_hat: diagonal part + off-diagonal cross terms (eq. A.2-A.5).
    rho_diag = float(np.trace(pi_mat))
    # theta_ii,ij = AsyCov(sqrt(T) s_ii, sqrt(T) s_ij) and similarly jj,ij.
    term1 = (x ** 3).T @ x / t                         # E[x_i^3 x_j]
    help_mat = term1 - var[:, None] * s                # theta for (ii, ij)
    np.fill_diagonal(help_mat, 0.0)
    # cross term: rbar * sum_{i!=j} ( sd_j/sd_i * help_ij + sd_i/sd_j * help_ji ).
    ratio = np.outer(sd, 1.0 / sd)                     # sd_i / sd_j
    rho_off = rbar * float((ratio.T * help_mat + ratio * help_mat.T).sum()) / 2.0
    rho_hat = rho_diag + rho_off

    # kappa_hat = ||S - F||_F^2 (gamma denominator).
    diff = s - f
    kappa_hat = float(np.sum(diff * diff))
    if kappa_hat <= 0.0:
        return s.copy(), f, 0.0
    gamma = float(np.clip((pi_hat - rho_hat) / (kappa_hat * t), 0.0, 1.0))
    sigma_tilde = (1.0 - gamma) * s + gamma * f
    return 0.5 * (sigma_tilde + sigma_tilde.T), f, gamma


def ledoit_wolf_shrinkage(
    sigma_hat: np.ndarray, target: str = "constant_correlation"
) -> Tuple[np.ndarray, float]:
    """Backward-compatible matrix-only LW shrinkage (used by tests / S-TEST).

    Without the raw observations the LW(2004) fourth-moment pi/rho estimators
    cannot be formed, so this falls back to the well-conditioned single-target
    intensity gamma = pi_proxy / ||S - F||^2 with an EXPLICIT proxy label. For
    the analytically-optimal LW intensity used in the headline pipeline, call
    `ledoit_wolf_constant_correlation` with the bootstrap-mean observations.
    Returns (Sigma_tilde, gamma); gamma clipped to [0, 1].
    """
    s = np.asarray(sigma_hat, dtype=float)
    n = s.shape[0]
    if s.shape != (n, n):
        raise ValueError("sigma_hat must be square")
    var = np.diag(s).copy()
    var = np.where(var <= 0, 1e-12, var)
    sd = np.sqrt(var)

    if target == "scaled_identity":
        mu = float(np.trace(s) / n)
        f = mu * np.eye(n)
    elif target == "constant_correlation":
        denom = np.outer(sd, sd)
        denom = np.where(denom <= 0, 1e-12, denom)
        corr = s / denom
        off = corr[~np.eye(n, dtype=bool)]
        rbar = float(off.mean()) if off.size else 0.0
        f = rbar * np.outer(sd, sd)
        np.fill_diagonal(f, var)
    else:
        raise ValueError(f"unknown LW target {target!r}")

    diff = s - f
    denom_pi = float(np.sum(diff * diff))
    if denom_pi <= 0.0:
        return s.copy(), 0.0
    disp = float(np.sum((s - np.diag(np.diag(s))) ** 2))
    pi_proxy = disp / max(1, n)
    gamma = float(np.clip(pi_proxy / denom_pi, 0.0, 1.0))
    sigma_tilde = (1.0 - gamma) * s + gamma * f
    return sigma_tilde, gamma


def ledoit_wolf_gamma_lowrank(factor: np.ndarray) -> float:
    """Ledoit-Wolf shrinkage intensity from the low-rank factor (constant-
    correlation target), without forming the n x n Sigma_hat.

    gamma = clip( pi_hat / ||S - F||^2 , 0, 1) with pi_hat approximated by the
    off-diagonal dispersion scaled by 1/n (matching ledoit_wolf_shrinkage). All
    needed quantities are computable from C in O(n) / O(m^2).
    """
    c = np.asarray(factor, dtype=float)
    m, n = c.shape
    var = (c * c).sum(axis=0) / (m - 1)  # diagonal of Sigma_hat
    var = np.where(var <= 0, 1e-12, var)
    sd = np.sqrt(var)
    # ||Sigma_hat||_F^2 = sum of squared singular values = ||C^T C/(m-1)||_F^2.
    gram = (c @ c.T) / (m - 1)
    fro_sq_full = float(np.sum(gram * gram))  # = ||Sigma_hat||_F^2 (trace(S^2))
    sum_diag_sq = float(np.sum(var * var))
    off_diag_sq = max(0.0, fro_sq_full - sum_diag_sq)  # sum of squared off-diags
    # Constant-correlation target F: diag = var, off = rbar*sd_i*sd_j.
    # ||Sigma_hat - F||^2 = sum_{i!=j} (S_ij - rbar*sd_i sd_j)^2.
    # rbar = mean off-diagonal correlation.
    sd_outer_sq = float(np.sum(np.outer(var, var)) - sum_diag_sq)  # sum sd_i^2 sd_j^2, i!=j
    # mean correlation: sum_{i!=j} S_ij/(sd_i sd_j) / (n(n-1)). We approximate
    # the cross term via the factor; use a consistent estimate of rbar.
    # corr_ij = S_ij/(sd_i sd_j); sum corr = (1/sd)^T S (1/sd) - n.
    inv_sd = 1.0 / sd
    quad = float(inv_sd @ (gram_cross(c, inv_sd)))  # (1/sd)^T S (1/sd)
    sum_corr_off = quad - float(np.sum(inv_sd * var * inv_sd))  # subtract diag (=n)
    denom_pairs = n * (n - 1)
    rbar = (sum_corr_off / denom_pairs) if denom_pairs > 0 else 0.0
    # ||S - F||^2 over off-diagonals = sum S_ij^2 - 2 rbar sum S_ij sd_i sd_j
    #   + rbar^2 sum sd_i^2 sd_j^2.
    sum_S_sdsd = float(sd @ (gram_cross(c, sd)))  # sum_ij S_ij sd_i sd_j (incl diag)
    sum_S_sdsd_off = sum_S_sdsd - float(np.sum(var * var))  # subtract diag S_ii sd_i^2=var^2
    diff_sq = off_diag_sq - 2.0 * rbar * sum_S_sdsd_off + (rbar ** 2) * sd_outer_sq
    if diff_sq <= 0:
        return 0.0
    pi_hat = off_diag_sq / max(1, n)
    return float(np.clip(pi_hat / diff_sq, 0.0, 1.0))


def gram_cross(factor: np.ndarray, vec: np.ndarray) -> np.ndarray:
    """Compute Sigma_hat @ vec = C^T (C vec) / (m-1) without forming Sigma_hat."""
    c = np.asarray(factor, dtype=float)
    m = c.shape[0]
    return (c.T @ (c @ vec)) / (m - 1)


def condition_diag_lowrank(factor: np.ndarray, gamma_lw: float) -> CovDiag:
    """Conditioning of the LW-shrunk covariance from the low-rank factor.

    Pre-shrinkage Sigma_hat has rank <= m (m = #resamples); when m < n it is
    singular by construction so kappa_pre = inf (the FATAL-2 / E1 regime). The
    post-shrinkage extreme eigenvalues are bounded analytically:
      lam_max(Sigma_tilde) <= (1-g) lam_max(Sigma_hat) + g lam_max(F)
      lam_min(Sigma_tilde) >= g lam_min(F)   (>0, F well-conditioned)
    We report the kappa upper bound (conservative for the ILL-COND guard).
    """
    c = np.asarray(factor, dtype=float)
    m, n = c.shape
    lam_max_hat, lam_min_hat, trace, rank_ub = cov_extreme_eigs_lowrank(c)
    top_share = (lam_max_hat / trace) if trace > 0 else 1.0

    if gamma_lw <= 0.0:
        # No shrinkage: kappa is inf if rank-deficient, else lam_max/lam_min.
        kappa = (lam_max_hat / lam_min_hat) if (rank_ub >= n and lam_min_hat > 0) \
            else np.inf
    else:
        # Constant-correlation target F: build its extreme eigenvalues cheaply.
        var = (c * c).sum(axis=0) / (m - 1)
        var = np.where(var <= 0, 1e-12, var)
        # F = rbar * sd sd^T + diag(var (1 - rbar)). With rbar in [0,1) F is PSD
        # with lam_min(F) >= min_i var_i (1 - rbar) and
        # lam_max(F) <= max_i var_i (1 - rbar) + rbar * sum_i var_i.
        sd = np.sqrt(var)
        inv_sd = 1.0 / sd
        gram = (c @ c.T) / (m - 1)
        quad = float(inv_sd @ gram_cross(c, inv_sd))
        sum_corr_off = quad - float(np.sum(inv_sd * var * inv_sd))
        denom_pairs = n * (n - 1)
        rbar = float(np.clip(sum_corr_off / denom_pairs if denom_pairs else 0.0,
                             0.0, 0.999))
        v_min = float(var.min())
        v_max = float(var.max())
        v_sum = float(var.sum())
        lam_min_F = max(1e-12, v_min * (1.0 - rbar))
        lam_max_F = v_max * (1.0 - rbar) + rbar * v_sum
        lam_max_t = (1.0 - gamma_lw) * lam_max_hat + gamma_lw * lam_max_F
        lam_min_t = gamma_lw * lam_min_F  # lower bound (PSD floor)
        kappa = (lam_max_t / lam_min_t) if lam_min_t > 0 else np.inf

    log10_kappa = float(np.log10(kappa)) if np.isfinite(kappa) and kappa > 0 else np.inf
    return CovDiag(kappa=float(kappa), log10_kappa=log10_kappa,
                   top_eig_share=float(top_share), gamma_lw=float(gamma_lw))


def condition_diag_measured(sigma_tilde: np.ndarray, gamma_lw: float) -> CovDiag:
    """Condition number of the ACTUAL matrix AKM runs on (corrects red-team A2).

    Eigendecomposes the dense, post-shrinkage sigma_tilde that the estimator
    consumes -- NOT an analytic upper bound. For leaderboard-scale N the extreme
    eigenvalues are taken via scipy's subset solver to avoid an O(N^3) full
    decomposition, but they are the eigenvalues of the real matrix, so the
    reported kappa is the measured condition number of the object AKM uses.
    """
    return condition_diag(np.asarray(sigma_tilde, dtype=float), gamma_lw=gamma_lw)


def condition_diag(sigma: np.ndarray, gamma_lw: float = 0.0) -> CovDiag:
    """Condition number, log10, and leading-eigenvector variance share (spec 3.1).

    For large matrices only the extreme eigenvalues are needed for kappa, so we
    use scipy's subset solver (lambda_max + lambda_min) and the matrix trace for
    the top-eigenvector share, avoiding a full O(N^3) eigendecomposition.
    """
    from scipy.linalg import eigh as scipy_eigh

    s = np.asarray(sigma, dtype=float)
    s_sym = 0.5 * (s + s.T)
    n = s_sym.shape[0]
    total = float(np.trace(s_sym))
    try:
        if n > 400:
            lam_lo = float(scipy_eigh(s_sym, eigvals_only=True,
                                      subset_by_index=[0, 0])[0])
            lam_hi = float(scipy_eigh(s_sym, eigvals_only=True,
                                      subset_by_index=[n - 1, n - 1])[0])
        else:
            eig = np.linalg.eigvalsh(s_sym)
            lam_lo = float(eig[0])
            lam_hi = float(eig[-1])
    except (np.linalg.LinAlgError, ValueError):
        return CovDiag(kappa=np.inf, log10_kappa=np.inf, top_eig_share=1.0,
                       gamma_lw=gamma_lw)
    lam_max = max(0.0, lam_hi)
    lam_min = lam_lo if lam_lo > 0 else 0.0
    kappa = (lam_max / lam_min) if lam_min > 0 else np.inf
    top_share = (lam_max / total) if total > 0 else 1.0
    log10_kappa = float(np.log10(kappa)) if np.isfinite(kappa) and kappa > 0 else np.inf
    return CovDiag(kappa=float(kappa), log10_kappa=log10_kappa,
                   top_eig_share=float(top_share), gamma_lw=float(gamma_lw))


__all__ = [
    "CovDiag", "draw_item_scores", "column_means", "draw_population_samples",
    "block_bootstrap_cov", "ledoit_wolf_shrinkage",
    "ledoit_wolf_constant_correlation",
    "condition_diag", "condition_diag_measured",
]
