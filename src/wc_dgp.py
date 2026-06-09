"""Data-generating process: true abilities and block/family covariance.

Spec section 1. SYNTHETIC ONLY. X ~ Normal(theta, Sigma), per-model mean scores.
The covariance is built via a PSD-by-construction latent-factor model so the
near-collinear-merge regime (rho_high -> 1) is reachable and the spectrum is
controllable. Pure functions; immutable outputs (numpy arrays not mutated
in place after construction).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import numpy as np

from wc_config import resolve_clusters


@dataclass(frozen=True)
class DgpCell:
    """Fully-resolved DGP parameters for one grid cell. Immutable."""

    theta: np.ndarray  # true abilities (N,), theta[0] = winner
    sigma_eff: float  # per-model std of the mean
    n_models: int
    n_clusters: int
    rho_high: float
    rho_low: float
    cluster_of: np.ndarray  # (N,) cluster index per model
    loadings: Mapping[str, float]  # factor loadings provenance


def sigma_eff_from_items(p: float, k_items: int) -> float:
    """Per-model std of the mean over k binary items: sqrt(p(1-p)/k) (spec 1.4)."""
    if not (0.0 < p < 1.0):
        raise ValueError(f"p must be in (0,1), got {p}")
    if k_items < 1:
        raise ValueError(f"k_items must be >= 1, got {k_items}")
    return float(np.sqrt(p * (1.0 - p) / k_items))


def build_true_abilities(
    n_models: int, delta: float, s_tail: float, mu_top: float
) -> np.ndarray:
    """True abilities theta (spec 1.1).

    theta[0] = mu_top (winner); theta[1] = mu_top - delta (runner-up);
    theta[2:] = a dense near-peer cloud packed under the runner-up with
    exponential spacing (mirrors merge-heavy leaderboard tops).
    """
    if n_models < 2:
        raise ValueError("n_models must be >= 2")
    if delta < 0.0:
        raise ValueError("delta must be >= 0")
    theta = np.empty(n_models, dtype=float)
    theta[0] = mu_top
    theta[1] = mu_top - delta
    if n_models > 2:
        idx = np.arange(1, n_models - 1, dtype=float)
        # Exponential spacing: dense just below the runner-up, fanning out.
        gaps = s_tail * (1.0 - np.exp(-idx / max(1.0, (n_models - 2) / 4.0)))
        theta[2:] = theta[1] - gaps
    return theta  # constructed once, never mutated downstream


def assign_clusters(n_models: int, n_clusters: int, rng: np.random.Generator) -> np.ndarray:
    """Assign models to clusters with UNEVEN sizes (spec 1.2).

    One or two large near-duplicate families absorb most of the top mass; the
    remainder are singletons / small families. Top models (low index) are
    biased toward the large families to mirror merge-heavy leaderboard tops.
    """
    if n_clusters < 1 or n_clusters > n_models:
        raise ValueError(f"n_clusters out of range: {n_clusters} for N={n_models}")
    if n_clusters == 1:
        return np.zeros(n_models, dtype=int)
    # Dirichlet with a heavy head -> a couple of dominant families.
    conc = np.full(n_clusters, 0.3)
    conc[0] = 6.0  # dominant family
    if n_clusters > 1:
        conc[1] = 3.0  # second large family
    probs = rng.dirichlet(conc)
    # Top models tilted toward the dominant family (merges of the leader).
    cluster_of = rng.choice(n_clusters, size=n_models, p=probs)
    head = min(n_models, max(2, n_models // 20))
    cluster_of[:head] = 0
    return cluster_of.astype(int)


def build_covariance(cell: Mapping[str, object], rng: np.random.Generator) -> DgpCell:
    """Resolve a grid cell into theta + factor-model covariance metadata (spec 1).

    R is realized implicitly through the latent factors at sample time
    (see wc_sampling). Here we fix theta, cluster structure and loadings.
    """
    from wc_config import default_run

    run = default_run()
    n_models = int(cell["n_models"])
    rho_high = float(cell["rho_high"])
    rho_low = float(cell["rho_low"])
    p = float(cell["p_accuracy"])
    k_items = int(cell["k_items"])
    delta_over_sigma = float(cell["delta_over_sigma"])

    sigma_eff = sigma_eff_from_items(p, k_items)
    delta = delta_over_sigma * sigma_eff  # TRUE top-gap scaled by sigma_eff
    theta = build_true_abilities(n_models, delta, run.s_tail, run.mu_top)
    n_clusters = resolve_clusters(str(cell["clusters_rule"]), n_models)
    cluster_of = assign_clusters(n_models, n_clusters, rng)

    # Idiosyncratic loading; floored to a tiny positive value so the
    # near-collinear-merge regime (rho_high+rho_low -> 1) stays numerically PSD
    # while driving Sigma toward singularity (the FATAL-2 stress, spec 1.2).
    resid_floor = 1.0e-6
    resid = max(resid_floor, 1.0 - rho_high - rho_low)
    loadings = {
        "a_cluster": float(np.sqrt(rho_high)),
        "b_global": float(np.sqrt(rho_low)),
        "c_resid": float(np.sqrt(resid)),
        "sigma_eff": sigma_eff,
    }
    return DgpCell(
        theta=theta,
        sigma_eff=sigma_eff,
        n_models=n_models,
        n_clusters=n_clusters,
        rho_high=rho_high,
        rho_low=rho_low,
        cluster_of=cluster_of,
        loadings=loadings,
    )


def population_covariance(dgp: DgpCell) -> np.ndarray:
    """The TRUE population correlation->covariance Sigma implied by the factor
    model (spec 1.2): within-cluster rho_high, cross-cluster rho_low, unit-
    residual. Used as the 'known-Sigma' reference arm (S-TEST 4)."""
    n = dgp.n_models
    same = dgp.cluster_of[:, None] == dgp.cluster_of[None, :]
    r = np.where(same, dgp.rho_high + dgp.rho_low, dgp.rho_low)
    np.fill_diagonal(r, 1.0)
    sd = dgp.sigma_eff
    return (sd * sd) * r


__all__ = [
    "DgpCell", "sigma_eff_from_items", "build_true_abilities",
    "assign_clusters", "build_covariance", "population_covariance",
]
