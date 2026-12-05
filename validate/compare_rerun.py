"""Compare the clean rerun of the sealed runner with the original run by PROTOCOL.md's rule: exact match."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
ORIG = PKG / "results/extension/intervals.json"
NEW = PKG / "results/rerun/pkg/results/extension/intervals.json"
OUT = PKG / "results/rerun.json"


def leaves(x, path=""):
    if isinstance(x, dict):
        for k in sorted(x):
            yield from leaves(x[k], f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def main() -> None:
    a, b = dict(leaves(json.loads(ORIG.read_text()))), dict(leaves(json.loads(NEW.read_text())))
    diffs = [{"field": p, "original": a.get(p), "rerun": b.get(p)} for p in sorted(set(a) | set(b)) if a.get(p) != b.get(p) or (p in a) != (p in b)]
    sha = {str(p.relative_to(PKG)): hashlib.sha256(p.read_bytes()).hexdigest() for p in (ORIG, NEW)}
    rec = {"label": "clean rerun",
           "environment": "same locked venv (environment/.venv from environment/uv.lock, not rebuilt), python -B -I, PYTHONDONTWRITEBYTECODE=1, UV_NO_CACHE=1, sealed files copied to results/rerun/pkg, no __pycache__ present",
           "commands": ["cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env PYTHONDONTWRITEBYTECODE=1 PYTHONNOUSERSITE=1 UV_NO_CACHE=1 ./environment/.venv/bin/python -B -I ./results/rerun/pkg/scripts/run_extension.py",
                        "python3 -B validate/compare_rerun.py"],
           "methods_rerun": "all 45 intervals: 10 primary Kimi and Sonnet pairs, the Qwen positive control and the other Qwen pairs, at k = 5, 7, 9",
           "compared": sorted(set(a) | set(b)),
           "excluded_fields": ["progress.jsonl timestamps", "receipt timings (no receipt written in the rerun)"],
           "tolerances": {"all fields": "exact (PROTOCOL.md Rerun tolerance: fixed seed reproduces every interval end and class exactly)"},
           "file_sha256": sha,
           "byte_identical": len(set(sha.values())) == 1,
           "matched": not diffs,
           "differences": diffs}
    with open(OUT, "x") as f:
        json.dump(rec, f, indent=1)
    print(json.dumps({"matched": rec["matched"], "fields": len(rec["compared"]), "differences": len(diffs), "byte_identical": rec["byte_identical"]}))


if __name__ == "__main__":
    main()
