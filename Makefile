# Reproduce-from-scratch harness (M3 gate, P8).
#
# Domain: post-selection inference for the top-ranked model on a public
# benchmark leaderboard. SYNTHETIC ONLY -- no network, no real leaderboard
# data. Author self-reference limited to "engineer in a regulated industrial
# sector". No employer / division / geography named anywhere.
#
# A fresh clone + `make reproduce` regenerates EVERY figure and headline number
# from scratch. The reproduce parameters below are the SINGLE canonical param
# set, identical to the headline run and to the committed reference (red-team A6
# fix): r_mc=400, b_boot=500, interior=40, seeds 101..505, grid_seed=2024. The
# reference (prereg/reproduce_reference.json) is DERIVED from this exact run via
# `make sim` (which passes --emit-reference), so the verifier cannot certify a
# baseline produced with different params. The run is seed-stable up to the
# Monte-Carlo tolerance enforced by `make verify`.

PYTHON ?= python3
SRC := src
R_MC ?= 400
B_BOOT ?= 500
INTERIOR ?= 40
ALPHA ?= 0.05

.PHONY: reproduce test sim figures verify reference clean smoke help

help:
	@echo "targets: reproduce | test | sim | figures | verify | smoke | clean"
	@echo "reproduce = test -> sim (r_mc=$(R_MC) b_boot=$(B_BOOT) interior=$(INTERIOR)) -> figures -> verify"

# Full reproduce: tests first (fail fast), then the pinned simulation + figures,
# then the verification gate against the committed reference numbers.
reproduce: test sim verify
	@echo "REPRODUCE: complete (sim + figures regenerated, verify PASS)"

test:
	cd $(SRC) && $(PYTHON) wc_tests.py

# wc_main writes results JSON + manifest AND regenerates all four figures.
# It does NOT touch the committed reference -- verify checks against the frozen
# reference, so a fresh sim must independently reproduce it (the real M3 gate).
sim:
	cd $(SRC) && $(PYTHON) wc_main.py --r-mc $(R_MC) --b-boot $(B_BOOT) \
		--interior $(INTERIOR) --alpha $(ALPHA)

# One-time / deliberate: regenerate the COMMITTED reference from a canonical run
# (A6: reference derived from the same params as the headline). Run this only
# when intentionally re-baselining; `make reproduce` must NOT depend on it.
reference:
	cd $(SRC) && $(PYTHON) wc_main.py --r-mc $(R_MC) --b-boot $(B_BOOT) \
		--interior $(INTERIOR) --alpha $(ALPHA) --emit-reference

# Regenerate figures only (requires an existing results JSON).
figures:
	cd $(SRC) && $(PYTHON) wc_figures.py

# Seed-controlled verification of the headline numbers against the frozen
# reference (prereg/reproduce_reference.json). Any mismatch beyond tolerance
# exits non-zero -> HALT.
verify:
	cd $(SRC) && $(PYTHON) wc_verify.py

# Tiny fast run for CI sanity (not a scientific reproduce).
smoke:
	cd $(SRC) && $(PYTHON) wc_main.py --smoke

clean:
	rm -f notebooks/wc_simulation_results.json notebooks/wc_simulation_manifest.json
	rm -f figures/fig_d_vs_gap.png figures/fig_d_vs_rho.png \
		figures/fig_viability_map.png figures/fig_kappa_shrinkage.png
	rm -rf $(SRC)/__pycache__

# ---------------- v0.2.0 gates (Workstreams B/E/A) ----------------
verify-citations:
	python3 src/cfp/verify_citations.py

m1-dryrun:
	python3 src/m1_dryrun.py --round1-auto-fail=true
	python3 src/m1_dryrun.py --round1-auto-fail=false

calibration-analyze:
	python3 calibration/analyze.py

calibration-prereg-check:
	python3 calibration/prereg_check.py
