"""Entry point: run the full pre-data winner's-curse simulation and emit
results + figures + manifest.

Usage:
  python3 src/wc_main.py            # full cost-bounded run
  python3 src/wc_main.py --smoke    # tiny smoke run (CI sanity)

SYNTHETIC ONLY. No network access. Author self-reference limited to
"engineer in a regulated industrial sector".
"""

from __future__ import annotations

import argparse
import sys
import time

import wc_config as cfg
from wc_figures import generate_all
from wc_run import run_simulation, write_outputs, write_reference


def _parse_args(argv):
    p = argparse.ArgumentParser(description="winner's-curse pre-data simulation")
    p.add_argument("--smoke", action="store_true",
                   help="tiny fast run for sanity checks")
    # Defaults pinned to the Makefile reproduce params (A6: ONE canonical param
    # set for headline + reproduce, so `make reproduce` regenerates the exact
    # headline numbers and the verifier certifies them).
    p.add_argument("--r-mc", type=int, default=400,
                   help="Monte-Carlo draws per cell (default 400, Makefile pin)")
    p.add_argument("--b-boot", type=int, default=500,
                   help="block-bootstrap resamples (default 500, Makefile pin)")
    p.add_argument("--interior", type=int, default=40,
                   help="Latin-hypercube interior cells (default 40)")
    p.add_argument("--alpha", type=float, default=0.05, help="headline alpha")
    p.add_argument("--emit-reference", action="store_true",
                   help="rewrite prereg/reproduce_reference.json from THIS run "
                        "(A6: reference derived from the same params as headline)")
    return p.parse_args(argv)


def main(argv) -> int:
    args = _parse_args(argv)
    grid = cfg.default_grid()
    if args.smoke:
        run = cfg.RunSpec(r_mc=60, b_bootstrap=60, seeds=(11, 22, 33, 44, 55))
        n_interior = 6
    else:
        run = cfg.RunSpec(r_mc=args.r_mc, b_bootstrap=args.b_boot)
        n_interior = args.interior

    if not (0.0 < args.alpha < 1.0):
        raise ValueError(f"alpha must be in (0,1): {args.alpha}")

    t0 = time.time()
    results = run_simulation(
        grid=grid, run=run, n_interior=n_interior, grid_seed=2024,
        alpha=args.alpha,
    )
    paths = write_outputs(results)
    if args.emit_reference:
        ref_path = write_reference(results)
        print(f"reference={ref_path} (derived from this run; A6)")
    fig_paths = generate_all()

    elapsed = time.time() - t0
    # Single concise stdout summary (not debug debris): the run receipt.
    verdict = results["framing_decision"]["recommendation"]
    n_cells = results["n_cells"]
    print(f"cells={n_cells} seeds={len(run.seeds)} r_mc={run.r_mc} "
          f"b_boot={run.b_bootstrap} elapsed={elapsed:.0f}s")
    print(f"D*_alpha0.05={results['framing_decision']['d_star_frozen_alpha_0.05']}")
    print(f"FRAMING RECOMMENDATION = {verdict}")
    print(f"results={paths['results']} sha256={paths['sha256'][:16]}...")
    for fp in fig_paths:
        print(f"figure={fp}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
