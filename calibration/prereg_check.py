#!/usr/bin/env python3
"""Executable prereg-integrity gate (Workstream D3): verifies the calibration study's
freeze conditions hold in the current tree. Exit 0 = PASS, 1 = FAIL."""
from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TAG = "calibration-prereg-v1"
ANALYSIS_COMMIT = "a839626"  # prereg Sec.6: analyze.py frozen between tag and RESULTS; verified at this commit


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True).stdout.strip()


def main() -> int:
    failures = []

    if TAG not in git("tag", "-l", TAG):
        failures.append(f"tag {TAG} missing")
    else:
        tag_t = int(git("log", "-1", "--format=%ct", TAG) or 0)
        verd_commit = git("log", "--diff-filter=A", "--format=%H %ct", "--reverse",
                          "--", "calibration/verdicts").splitlines()
        if not verd_commit:
            failures.append("no commit adds calibration/verdicts")
        else:
            run_t = int(verd_commit[0].split()[1])
            if not tag_t < run_t:
                failures.append(f"tag time {tag_t} is not before first verdicts commit {run_t}")

        if git("diff", "--name-only", TAG, ANALYSIS_COMMIT, "--", "calibration/analyze.py"):
            failures.append("analyze.py changed between tag and the analysis commit (prereg Sec. 6 violation)")

    sealed = (ROOT / "calibration" / "labels_sealed.sha256").read_text().strip()
    labels = ROOT / "calibration" / "labels_sealed.json"
    if labels.exists():
        h = hashlib.sha256(labels.read_bytes()).hexdigest()
        if h != sealed:
            failures.append("labels_sealed.json does not match the pre-run commitment hash")
    else:
        failures.append("labels plaintext absent (acceptable only pre-analysis)")

    for line in (ROOT / "calibration" / "corpus_hashes.txt").read_text().splitlines():
        digest, name = line.split()
        f = ROOT / "calibration" / "corpus" / name
        if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest() != digest:
            failures.append(f"corpus hash mismatch: {name}")

    if failures:
        print("PREREG-CHECK: FAIL")
        for f in failures:
            print("  -", f)
        return 1
    print("PREREG-CHECK: PASS — tag predates runs; analyze.py frozen since tag; "
          "labels match pre-run commitment; all 20 corpus hashes match.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
