"""Viability-map figures (spec section 6). Every figure has a backing notebook
(Rule 2): the figures are regenerated from the JSON results file produced by
wc_run, not from any external data.

Produces:
  - fig_d_vs_gap.png       : D vs delta/sigma at fixed (N,K,C), per rho_high
  - fig_d_vs_rho.png       : D vs rho_high at fixed gap, per N
  - fig_viability_map.png  : informative-rate heatmap (delta x rho_high) + anchor
  - fig_kappa_shrinkage.png: kappa before/after Ledoit-Wolf (FATAL-2)
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Mapping, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
FIGURES = ROOT / "figures"
NOTEBOOKS = ROOT / "notebooks"


def _load_results() -> Mapping[str, object]:
    path = NOTEBOOKS / "wc_simulation_results.json"
    if not path.exists():
        raise FileNotFoundError(f"results not found: {path}; run wc_run first")
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def _metric(cell: Mapping[str, object], name: str, stat: str = "mean") -> float:
    val = cell["metrics"][name][stat]
    return float("nan") if val is None else float(val)


def fig_d_vs_gap(results: Mapping[str, object]) -> Path:
    """D vs delta/sigma_eff at the (delta x rho) slice config, per rho_high."""
    cells = [c for c in results["cells"] if c.get("tag") == "slice_delta_rho"]
    if not cells:
        raise ValueError("no slice_delta_rho cells for fig_d_vs_gap")
    rhos = sorted({float(c["rho_high"]) for c in cells})
    fig, ax = plt.subplots(figsize=(7, 5))
    for rho in rhos:
        sub = sorted([c for c in cells if float(c["rho_high"]) == rho],
                     key=lambda c: float(c["delta_over_sigma"]))
        xs = [float(c["delta_over_sigma"]) for c in sub]
        ys = [_metric(c, "d_point") for c in sub]
        ax.plot(xs, ys, marker="o", label=f"rho_high={rho}")
    ax.axhline(0.0, color="grey", lw=0.8, ls="--")
    ax.set_xlabel("true top-gap  delta / sigma_eff")
    ax.set_ylabel("D  =  1 - corrected_lead / naive_lead")
    ax.set_title("Winner's-curse shrinkage D vs true top-gap (synthetic)")
    ax.legend()
    ax.grid(alpha=0.3)
    out = FIGURES / "fig_d_vs_gap.png"
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def fig_d_vs_rho(results: Mapping[str, object]) -> Path:
    """D vs rho_high at a fixed gap, using the slice cells."""
    cells = [c for c in results["cells"] if c.get("tag") == "slice_delta_rho"]
    gaps = sorted({float(c["delta_over_sigma"]) for c in cells})
    # Pick a small/moderate gap where the correction is active.
    target_gap = min(gaps, key=lambda g: abs(g - 1.0))
    sub = sorted([c for c in cells if float(c["delta_over_sigma"]) == target_gap],
                 key=lambda c: float(c["rho_high"]))
    fig, ax = plt.subplots(figsize=(7, 5))
    xs = [float(c["rho_high"]) for c in sub]
    ys = [_metric(c, "d_point") for c in sub]
    wd = [_metric(c, "well_defined_rate") for c in sub]
    coll = [_metric(c, "contrast_collapse_rate") for c in sub]
    ax.plot(xs, ys, marker="o", color="tab:blue", label="D point (oracle)")
    ax2 = ax.twinx()
    ax2.plot(xs, wd, marker="s", color="tab:green", ls="--",
             label="well-defined rate")
    ax2.plot(xs, coll, marker="^", color="tab:red", ls=":",
             label="contrast-collapse rate (lead undefined)")
    ax.set_xlabel("within-family correlation  rho_high")
    ax.set_ylabel("D (oracle arm)", color="tab:blue")
    ax2.set_ylabel("rate", color="tab:red")
    ax2.set_ylim(0, 1.05)
    ax.set_title(f"D and definedness vs rho_high (gap delta/sigma={target_gap})")
    ax.grid(alpha=0.3)
    lines1, labels1 = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines1 + lines2, labels1 + labels2, fontsize=8, loc="center right")
    out = FIGURES / "fig_d_vs_rho.png"
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def fig_viability_map(results: Mapping[str, object]) -> Path:
    """Two-panel viability map over (delta/sigma x rho_high): (left) the oracle
    MAGNITUDE-INFORMATIVE rate, (right) the oracle CONTRAST-COLLAPSE rate (the
    fraction of draws where the lead estimand is UNDEFINED). The right panel is
    the honest finding: the near-collinear regime where AKM cannot define a lead
    correction even with Sigma known exactly."""
    cells = [c for c in results["cells"] if c.get("tag") == "slice_delta_rho"]
    gaps = sorted({float(c["delta_over_sigma"]) for c in cells})
    rhos = sorted({float(c["rho_high"]) for c in cells})
    inf_grid = np.full((len(rhos), len(gaps)), np.nan)
    coll_grid = np.full((len(rhos), len(gaps)), np.nan)
    for c in cells:
        gi = gaps.index(float(c["delta_over_sigma"]))
        ri = rhos.index(float(c["rho_high"]))
        inf_grid[ri, gi] = _metric(c, "informative_rate")
        coll_grid[ri, gi] = _metric(c, "contrast_collapse_rate")

    anchor_rows = results.get("anchor_verdict", {}).get("rows", [])
    region = anchor_rows[0].get("region", "?") if anchor_rows else "?"
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))
    panels = (
        (axes[0], inf_grid, "MAGNITUDE-INFORMATIVE rate (oracle arm)", "viridis"),
        (axes[1], coll_grid, "CONTRAST-COLLAPSE rate (lead UNDEFINED)", "magma"),
    )
    for ax, grid, title, cmap in panels:
        im = ax.imshow(grid, origin="lower", aspect="auto", cmap=cmap,
                       vmin=0.0, vmax=1.0)
        ax.set_xticks(range(len(gaps)))
        ax.set_xticklabels([str(g) for g in gaps])
        ax.set_yticks(range(len(rhos)))
        ax.set_yticklabels([str(r) for r in rhos])
        ax.set_xlabel("true top-gap  delta / sigma_eff")
        ax.set_ylabel("within-family correlation  rho_high")
        ax.set_title(title, fontsize=10)
        for ri in range(len(rhos)):
            for gi in range(len(gaps)):
                v = grid[ri, gi]
                if not np.isnan(v):
                    ax.text(gi, ri, f"{v:.2f}", ha="center", va="center",
                            color="white" if v < 0.5 else "black", fontsize=8)
        fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    fig.suptitle(
        "Synthetic viability map (headline = ORACLE arm: true Sigma, correctly "
        f"specified)\nreal-leaderboard anchor (N=4500, high rho, clear-#1) -> "
        f"{region}", fontsize=11)
    out = FIGURES / "fig_viability_map.png"
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def fig_kappa_shrinkage(results: Mapping[str, object]) -> Path:
    """Condition number before/after Ledoit-Wolf across the (N x K) slice."""
    cells = [c for c in results["cells"] if c.get("tag") == "slice_n_k"]
    if not cells:
        cells = list(results["cells"])
    cells = sorted(cells, key=lambda c: (int(c["n_models"]), int(c["k_items"])))
    labels = [f"N{c['n_models']}/K{c['k_items']}" for c in cells]
    kpre = [_metric(c, "kappa_pre") for c in cells]
    kpost = [_metric(c, "kappa_post") for c in cells]

    def _safe_log(v):
        return np.log10(v) if np.isfinite(v) and v > 0 else 21.0  # inf -> cap

    fig, ax = plt.subplots(figsize=(max(8, len(cells) * 0.4), 5))
    xs = np.arange(len(cells))
    ax.bar(xs - 0.2, [_safe_log(v) for v in kpre], width=0.4, label="pre-shrinkage")
    ax.bar(xs + 0.2, [_safe_log(v) for v in kpost], width=0.4, label="post Ledoit-Wolf")
    ax.axhline(10.0, color="red", ls="--", lw=1, label="ILL-COND prereg (1e10)")
    ax.axhline(8.0, color="orange", ls=":", lw=1, label="post-shrink guard (1e8)")
    ax.set_xticks(xs)
    ax.set_xticklabels(labels, rotation=90, fontsize=7)
    ax.set_ylabel("log10( condition number kappa )")
    ax.set_title("FATAL-2: covariance conditioning before/after Ledoit-Wolf")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, axis="y")
    out = FIGURES / "fig_kappa_shrinkage.png"
    fig.tight_layout()
    fig.savefig(out, dpi=130)
    plt.close(fig)
    return out


def generate_all() -> Sequence[str]:
    FIGURES.mkdir(parents=True, exist_ok=True)
    results = _load_results()
    paths = [
        fig_d_vs_gap(results),
        fig_d_vs_rho(results),
        fig_viability_map(results),
        fig_kappa_shrinkage(results),
    ]
    return [str(p) for p in paths]


if __name__ == "__main__":
    for p in generate_all():
        print(p)
