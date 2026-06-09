"""Top-level runner for the winner's-curse pre-data simulation.

Sweeps the grid across >= 5 seeds, computes D* (frozen, deterministic),
aggregates per-cell metrics with cross-seed variance, builds the viability map
and the framing-decision packet, and emits machine-readable results + a seed +
sha256 manifest. SYNTHETIC ONLY -- no network, no real leaderboard data.

Author self-reference limited to "engineer in a regulated industrial sector".
No employer / division / geography named anywhere.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np

import wc_config as cfg
from wc_cell_eval import CellResult, evaluate_cell
from wc_dstar import compute_d_star, is_magnitude_informative
from wc_grid import build_grid

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOKS = ROOT / "notebooks"
FIGURES = ROOT / "figures"


def _sanitize(obj):
    """Make NaN/inf JSON-safe and convert numpy scalars to Python."""
    if isinstance(obj, dict):
        return {k: _sanitize(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_sanitize(v) for v in obj]
    if isinstance(obj, (np.floating,)):
        obj = float(obj)
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, float):
        if np.isnan(obj):
            return None
        if np.isinf(obj):
            return "Infinity" if obj > 0 else "-Infinity"
    return obj


def aggregate_across_seeds(results: Sequence[CellResult]) -> Mapping[str, object]:
    """Aggregate one cell's per-seed CellResults into a cross-seed summary with
    variance (the gate-(d) requirement: report variance across >= 5 seeds)."""
    if not results:
        raise ValueError("no results to aggregate")
    first = results[0]
    sig_keys = (
        "tag", "delta_over_sigma", "n_models", "rho_high", "rho_low",
        "clusters_rule", "n_clusters", "k_items", "p_accuracy", "sigma_eff",
        "alpha",
    )
    base = {k: getattr(first, k) for k in sig_keys}

    def stats(name: str) -> Mapping[str, float]:
        vals = np.array([getattr(r, name) for r in results], dtype=float)
        finite = vals[np.isfinite(vals)]
        if finite.size == 0:
            return {"mean": None, "std": None, "min": None, "max": None, "n": 0}
        return {
            "mean": float(np.mean(finite)),
            "std": float(np.std(finite, ddof=1)) if finite.size > 1 else 0.0,
            "min": float(np.min(finite)),
            "max": float(np.max(finite)),
            "n": int(finite.size),
        }

    metrics = (
        "d_point", "d_mc_se", "d_ci_low", "d_ci_high", "well_defined_rate",
        "d_gt0_rate", "informative_rate", "undefined_rate",
        "contrast_collapse_rate",
        "d_point_matched", "well_defined_rate_matched", "informative_rate_matched",
        "d_point_misspec", "well_defined_rate_misspec", "informative_rate_misspec",
        "kappa_pre", "kappa_post", "gamma_lw", "p_sel", "top_eig_share",
    )
    agg = {m: stats(m) for m in metrics}
    labels = [r.label for r in results]
    # Majority label across seeds.
    label_counts = {lab: labels.count(lab) for lab in set(labels)}
    majority = max(label_counts, key=label_counts.get)

    d_low_cross = agg["d_ci_low"]["mean"]
    region = is_magnitude_informative(
        label=majority,
        informative_rate=agg["informative_rate"]["mean"] or 0.0,
        d_point=agg["d_point"]["mean"] if agg["d_point"]["mean"] is not None else float("nan"),
        d_low=d_low_cross if d_low_cross is not None else float("nan"),
        threshold=cfg.INFORMATIVE_RATE_THRESHOLD,
    )
    return {
        **base,
        "seeds_n": len(results),
        "metrics": agg,
        "label_majority": majority,
        "label_counts": label_counts,
        "region": "MAGNITUDE-INFORMATIVE" if region else "MEASUREMENT-REQUIRED",
    }


def run_simulation(
    grid: cfg.GridSpec, run: cfg.RunSpec, n_interior: int, grid_seed: int,
    alpha: float,
) -> Mapping[str, object]:
    """Execute the full sweep. Returns the assembled results dict."""
    cells = build_grid(grid, n_interior=n_interior, seed=grid_seed)

    # D* constancy check (M-g): compute on the frozen reference at both alphas,
    # then re-compute again to confirm determinism (no data dependence).
    d_star_runs = {}
    for a in run.alpha_levels:
        s1 = compute_d_star(a)
        s2 = compute_d_star(a)
        drift = abs(s1.d_star - s2.d_star)
        if drift > 1e-12:
            raise RuntimeError(f"D* drift {drift} at alpha={a} -> HALT (M-g)")
        d_star_runs[f"alpha_{a}"] = {**asdict(s1), "constancy_drift": drift}

    per_cell_summaries = []
    start = time.time()
    for ci, cell in enumerate(cells):
        seed_results = []
        for seed in run.seeds:
            res = evaluate_cell(cell, seed=seed, alpha=alpha, run=run)
            seed_results.append(res)
        summary = aggregate_across_seeds(seed_results)
        summary["raw_seed_d_point"] = [
            None if not np.isfinite(r.d_point) else float(r.d_point)
            for r in seed_results
        ]
        per_cell_summaries.append(summary)

    elapsed = time.time() - start

    anchor = _anchor_verdict(per_cell_summaries)
    framing = _framing_packet(anchor, d_star_runs, alpha)

    return {
        "spec": "FATAL-1 pre-data simulation (P3), synthetic only",
        "domain": "post-selection inference for the top-ranked model on a "
                  "public benchmark leaderboard",
        "self_reference": "engineer in a regulated industrial sector",
        "alpha_headline": alpha,
        "seeds": list(run.seeds),
        "r_mc": run.r_mc,
        "b_bootstrap": run.b_bootstrap,
        "n_cells": len(cells),
        "elapsed_seconds": elapsed,
        "d_star": d_star_runs,
        "cells": per_cell_summaries,
        "anchor_verdict": anchor,
        "framing_decision": framing,
    }


def _anchor_verdict(summaries: Sequence[Mapping[str, object]]) -> Mapping[str, object]:
    """Locate the real-leaderboard anchor cells and report their region (6.3)."""
    anchors = [s for s in summaries if str(s.get("tag", "")).startswith("ANCHOR")]
    rows = []
    for s in anchors:
        rows.append({
            "tag": s["tag"],
            "n_models": s["n_models"],
            "rho_high": s["rho_high"],
            "k_items": s["k_items"],
            "delta_over_sigma": s["delta_over_sigma"],
            "label": s["label_majority"],
            "region": s["region"],
            # Headline = ORACLE arm (true Sigma, correctly specified).
            "informative_rate_mean": s["metrics"]["informative_rate"]["mean"],
            "well_defined_rate_mean": s["metrics"]["well_defined_rate"]["mean"],
            "d_gt0_rate_mean": s["metrics"]["d_gt0_rate"]["mean"],
            "d_point_mean": s["metrics"]["d_point"]["mean"],
            "undefined_rate_mean": s["metrics"]["undefined_rate"]["mean"],
            "contrast_collapse_rate_mean":
                s["metrics"]["contrast_collapse_rate"]["mean"],
            # A1/A3 separation: oracle (true+correct) vs matched (estimated both
            # sides) vs misspecified (population draws, estimated AKM Sigma).
            "d_point_matched_mean": s["metrics"]["d_point_matched"]["mean"],
            "well_defined_rate_matched_mean":
                s["metrics"]["well_defined_rate_matched"]["mean"],
            "d_point_misspec_mean": s["metrics"]["d_point_misspec"]["mean"],
            "informative_rate_misspec_mean":
                s["metrics"]["informative_rate_misspec"]["mean"],
            "kappa_pre_mean": s["metrics"]["kappa_pre"]["mean"],
            "kappa_post_mean": s["metrics"]["kappa_post"]["mean"],
            "p_sel_mean": s["metrics"]["p_sel"]["mean"],
        })
    any_informative = any(r["region"] == "MAGNITUDE-INFORMATIVE" for r in rows)
    return {"rows": rows, "any_magnitude_informative": any_informative}


def _framing_packet(
    anchor: Mapping[str, object], d_star_runs, alpha: float
) -> Mapping[str, object]:
    """Apply the spec-7 decision rule to the anchor verdict."""
    if anchor["any_magnitude_informative"]:
        recommend = "MAGNITUDE"
        rationale = (
            "Real-leaderboard anchor lands MAGNITUDE-INFORMATIVE at "
            ">=0.80 informative rate with D lower-interval > 0; magnitude "
            "framing (claim D >= D*) is viable. Freeze D* (alpha=0.05) under M2."
        )
    else:
        recommend = "MEASUREMENT"
        rationale = (
            "Real-leaderboard anchor is MEASUREMENT-REQUIRED under the ORACLE "
            "arm (X drawn from the TRUE population factor Sigma AND AKM fed that "
            "SAME true Sigma -- the only arm that is both correctly specified "
            "and uses the true factor covariance, as the red-team required). In "
            "that arm the LEAD CONTRAST eta = X_w - X_r is near-deterministic "
            "because the winner and runner-up are near-collinear merge-family "
            "members, so c'Sigma c collapses and AKM returns UNDEFINED on (near) "
            "every draw (the contrast-conditioning guard, A2). The honest "
            "finding is therefore NOT 'D~0': it is that the lead estimand is "
            "UNDEFINED / unidentifiable at realistic leaderboard scale even with "
            "Sigma known exactly. The matched and misspecified arms report a "
            "finite D~0 only because Ledoit-Wolf shrinkage moves the estimated "
            "covariance toward the constant-correlation target and thereby "
            "BREAKS the true near-collinearity -- i.e. the finite-D arms are a "
            "shrinkage artifact, exactly the dependence the red-team flagged "
            "(A3). Recommend MEASUREMENT framing, pre-committed under M6: "
            "estimand = magnitude AND DEFINEDNESS of the leaderboard winner's "
            "curse, and whether current rank-CI / Bradley-Terry certificates can "
            "see it. Magnitude framing (claim D >= D*) is NOT viable at "
            "realistic leaderboard scale -- stated plainly: the AKM lead "
            "correction is undefined where practitioners care, because the top "
            "contenders are statistically indistinguishable."
        )
    return {
        "recommendation": recommend,
        "rationale": rationale,
        "d_star_frozen_alpha_0.05": d_star_runs.get("alpha_0.05", {}).get("d_star"),
        "frozen_under_M2": [
            "candidate population = full submitted manifest",
            "selection rule = argmax of mean",
            "AKM median-unbiased / conditional estimator + tuning (alpha, "
            "one-sided argmax truncation, unconditional runner-up default arm)",
            "covariance estimator = block-bootstrap (block = subtask) + "
            "Ledoit-Wolf constant-correlation shrinkage",
            "D* deterministic boundary",
            "tie-handling = naive_lead<=0 -> UNDEFINED",
            f"chosen framing = {recommend}",
        ],
    }


def build_reproduce_reference(results: Mapping[str, object]) -> Mapping[str, object]:
    """Derive the M3 reproduce-gate reference DIRECTLY from a completed run
    (corrects red-team A6: the reference is no longer authored by hand with
    params that differ from the headline; it is a function of the SAME results
    object the headline numbers come from, so verify cannot certify a baseline
    produced with different params).

    Tolerances cover seed-controlled Monte-Carlo jitter. Anchors whose headline
    (oracle) D is undefined (contrast collapse) record D = null and are checked
    on the collapse/undefined rates and the label/region instead of a D value.
    """
    cells = results["cells"]
    tally: dict[str, int] = {}
    for c in cells:
        lab = c["label_majority"]
        tally[lab] = tally.get(lab, 0) + 1

    d_star = {
        key: {
            "d_star": float(val["d_star"]),
            "abs_tol": 1e-6,
            "constancy_drift_max": 1e-12,
        }
        for key, val in results["d_star"].items()
    }

    anchors = {}
    for row in results["anchor_verdict"]["rows"]:
        d_point = row.get("d_point_mean")
        anchors[row["tag"]] = {
            "d_point": d_point,
            "d_abs_tol": 0.05 if d_point is not None else None,
            "contrast_collapse_rate": row.get("contrast_collapse_rate_mean"),
            "undefined_rate": row.get("undefined_rate_mean"),
            "rate_abs_tol": 0.06,
            "p_sel": row.get("p_sel_mean"),
            "p_sel_abs_tol": 1e-9,
            "kappa_post_max": float(cfg.ILL_COND_KAPPA_POST_SHRINK),
            "label": row["label"],
            "region": row["region"],
        }

    mag = sum(1 for c in cells if c["region"] == "MAGNITUDE-INFORMATIVE")
    return {
        "_comment": (
            "Frozen reference for the M3 reproduce gate, DERIVED FROM the same "
            "canonical run as the headline numbers (red-team A6 fix: identical "
            "params r_mc/b_bootstrap/seeds/grid_seed). SYNTHETIC ONLY. Headline "
            "metrics mirror the ORACLE arm (X from the true population Sigma, AKM "
            "fed that same true Sigma). Anchors with a collapsed lead contrast "
            "record d_point=null and are verified on collapse/undefined rates "
            "and the label/region. abs_tol covers seed-controlled MC jitter."
        ),
        "run": {
            "n_cells": results["n_cells"],
            "seeds": list(results["seeds"]),
            "r_mc": results["r_mc"],
            "b_bootstrap": results["b_bootstrap"],
        },
        "d_star": d_star,
        "anchors": anchors,
        "anchor_any_magnitude_informative":
            results["anchor_verdict"]["any_magnitude_informative"],
        "framing_recommendation": results["framing_decision"]["recommendation"],
        "region_tally": {**tally, "count_abs_tol": 3},
        "magnitude_informative_region_cells": mag,
    }


def write_reference(results: Mapping[str, object]) -> str:
    """Write the reproduce reference derived from `results` to prereg/."""
    ref = build_reproduce_reference(results)
    ref_path = ROOT / "prereg" / "reproduce_reference.json"
    ref_path.parent.mkdir(parents=True, exist_ok=True)
    ref_path.write_text(json.dumps(_sanitize(ref), indent=2), encoding="utf-8")
    return str(ref_path)


def write_outputs(results: Mapping[str, object]) -> Mapping[str, str]:
    """Write JSON results + a sha256 / seed manifest. Returns paths + hashes."""
    NOTEBOOKS.mkdir(parents=True, exist_ok=True)
    out_path = NOTEBOOKS / "wc_simulation_results.json"
    payload = _sanitize(results)
    text = json.dumps(payload, indent=2, sort_keys=False)
    out_path.write_text(text, encoding="utf-8")
    sha = hashlib.sha256(text.encode("utf-8")).hexdigest()

    manifest = {
        "results_file": str(out_path),
        "sha256": sha,
        "seeds": results["seeds"],
        "r_mc": results["r_mc"],
        "b_bootstrap": results["b_bootstrap"],
        "n_cells": results["n_cells"],
        "synthetic_only": True,
        "network_access": False,
        "generated_unix": time.time(),
    }
    man_path = NOTEBOOKS / "wc_simulation_manifest.json"
    man_path.write_text(json.dumps(_sanitize(manifest), indent=2), encoding="utf-8")
    return {"results": str(out_path), "manifest": str(man_path), "sha256": sha}


__all__ = [
    "run_simulation", "aggregate_across_seeds", "write_outputs",
    "build_reproduce_reference", "write_reference",
]
