"""Grid construction: full enumeration of the anchor neighbourhood + four named
stress cells, plus a Latin-hypercube sub-sample of the interior (cost guard,
spec 1.5 / 8).

Pure functions; returns immutable tuples of validated cell dicts.
"""

from __future__ import annotations

from typing import Sequence

import numpy as np

import wc_config as cfg


def _lhs_indices(n_samples: int, n_levels: int, rng: np.random.Generator) -> np.ndarray:
    """Latin-hypercube style index draw: spread samples across levels."""
    if n_levels <= 0:
        raise ValueError("n_levels must be > 0")
    reps = int(np.ceil(n_samples / n_levels))
    pool = np.tile(np.arange(n_levels), reps)[: n_samples]
    rng.shuffle(pool)
    return pool


def build_grid(
    grid: cfg.GridSpec, n_interior: int, seed: int
) -> Sequence[dict]:
    """Return validated cells: named anchors/stress (full) + LHS interior."""
    rng = np.random.default_rng(seed)
    cells: list[dict] = []

    # 1. Named anchor + stress cells (full enumeration).
    for c in cfg.ANCHOR_CELLS:
        cell = dict(c)
        cfg.validate_cell(cell)
        cells.append(cell)

    # 2. Two-D dedicated slices for heatmaps: (delta x rho_high) at a fixed
    # mid-scale config, and (N x K) at fixed (delta, rho_high). These guarantee
    # the viability-map figures have backing cells (spec 6.2).
    cells.extend(_slice_delta_rho(grid))
    cells.extend(_slice_n_k(grid))

    # 3. Latin-hypercube interior sub-sample of the remaining factorial.
    # Interior LHS excludes N=4500 (real scale is fully enumerated by the named
    # anchor cells) to bound cost; N up to 1000 still exercises the interior.
    axes = {
        "delta_over_sigma": list(grid.delta_over_sigma),
        "n_models": [n for n in grid.n_models if n <= 1000],
        "rho_high": list(grid.rho_high),
        "rho_low": list(grid.rho_low),
        "clusters_rule": list(grid.clusters_rule),
        "k_items": list(grid.k_items),
        "p_accuracy": list(grid.p_accuracy),
    }
    idx = {k: _lhs_indices(n_interior, len(v), rng) for k, v in axes.items()}
    for i in range(n_interior):
        cell = {k: axes[k][int(idx[k][i])] for k in axes}
        cell["tag"] = "interior"
        try:
            cfg.validate_cell(cell)
        except ValueError:
            # Skip rho_high+rho_low>=1 combos rather than crash (cost guard).
            continue
        cells.append(cell)

    # Deduplicate on the parameter signature, keep first (named) tag.
    seen = set()
    unique: list[dict] = []
    for cell in cells:
        sig = (
            cell["delta_over_sigma"], cell["n_models"], cell["rho_high"],
            cell["rho_low"], cell["clusters_rule"], cell["k_items"],
            cell["p_accuracy"],
        )
        if sig in seen:
            continue
        seen.add(sig)
        unique.append(cell)
    return tuple(unique)


def _slice_delta_rho(grid: cfg.GridSpec) -> list[dict]:
    """(delta/sigma x rho_high) heatmap slice at a fixed mid config (spec 6.2)."""
    out = []
    for d in grid.delta_over_sigma:
        for rh in grid.rho_high:
            # Clamp cross-cluster rho so the factor model stays valid at rho=0.99.
            rho_low = min(0.1, max(0.0, 1.0 - rh - 1e-6))
            cell = {
                "delta_over_sigma": d, "n_models": 200, "rho_high": rh,
                "rho_low": rho_low, "clusters_rule": "n_over_10",
                "k_items": 1324, "p_accuracy": 0.6, "tag": "slice_delta_rho",
            }
            try:
                cfg.validate_cell(cell)
                out.append(cell)
            except ValueError:
                continue
    return out


def _slice_n_k(grid: cfg.GridSpec) -> list[dict]:
    """(N x K) heatmap slice at fixed (delta, rho_high) (spec 6.2).

    N capped at 1000 here for cost; the N=4500 real-scale rows are carried by
    the dedicated full-enumeration anchor cells (cost guard, spec 8).
    """
    out = []
    n_grid = [n for n in grid.n_models if n <= 1000]
    for n in n_grid:
        for k in grid.k_items:
            cell = {
                "delta_over_sigma": 2.0, "n_models": n, "rho_high": 0.9,
                "rho_low": 0.1, "clusters_rule": "five",
                "k_items": k, "p_accuracy": 0.6, "tag": "slice_n_k",
            }
            try:
                cfg.validate_cell(cell)
                out.append(cell)
            except ValueError:
                continue
    return out


__all__ = ["build_grid"]
