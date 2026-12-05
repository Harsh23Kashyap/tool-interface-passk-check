"""Discriminating-power check on the development slice (Qwen3Coder-30B only), run before the seal."""

from __future__ import annotations

import json
import math
import statistics
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
import passk  # noqa: E402

DEV_ACTOR = "qwen3-coder-30b"
K = 5
RESAMPLES = 2000
SEED = 20261202


def main() -> None:
    counts = passk.load_counts()
    base = counts[(DEV_ACTOR, "bashonly")]
    out = {"actor": DEV_ACTOR, "k": K, "resamples": RESAMPLES, "seed": SEED, "pairs": {}}
    for setup in passk.SETUPS[1:]:
        d = passk.paired_deltas(base, counts[(DEV_ACTOR, setup)], K)
        mean, lo, hi = passk.bootstrap_ci(d, RESAMPLES, SEED)
        sd = statistics.pstdev(d)
        out["pairs"][setup] = {"delta": mean, "ci95": [lo, hi], "excludes_zero": lo > 0 or hi < 0,
                               "discordant_instances": passk.discordant(d), "instances": len(d),
                               "sd_delta": sd, "mde_80pct_power": 2.8 * sd / math.sqrt(len(d))}
    with open(PKG / "results" / "dev" / "power_check.json", "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
