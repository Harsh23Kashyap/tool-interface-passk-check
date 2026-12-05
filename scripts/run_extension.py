"""Sealed extension runner: paired instance bootstrap CIs for pass^k deltas against BashOnly (PROTOCOL.md)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, "../../toolkit")
import passk  # noqa: E402
from prt import integrity  # noqa: E402

EVAL_ACTORS = ("kimi-k2.5", "sonnet4.5")
CONTROL_ACTOR = "qwen3-coder-30b"
RESAMPLES = 10000
SEED = 116
MARGIN = 0.03


def classify(lo: float, hi: float) -> str:
    if lo > 0 or hi < 0:
        return "resolved"
    if -MARGIN < lo and hi < MARGIN:
        return "tie"
    return "unresolved"


def leave_one_out_flips(deltas: list[float]) -> bool:
    """True if dropping the instance with the largest same-sign contribution flips or zeroes the mean."""
    total = sum(deltas)
    if total == 0:
        return True
    top = max(deltas) if total > 0 else min(deltas)
    rest = (total - top) / (len(deltas) - 1)
    return rest == 0 or (rest > 0) != (total > 0)


def analyse(counts: dict, actor: str, k: int) -> dict:
    base = counts[(actor, "bashonly")]
    out = {}
    for setup in passk.SETUPS[1:]:
        d = passk.paired_deltas(base, counts[(actor, setup)], k)
        mean, lo, hi = passk.bootstrap_ci(d, RESAMPLES, SEED)
        out[setup] = {"delta": mean, "ci95": [lo, hi], "class": classify(lo, hi),
                      "discordant_instances": passk.discordant(d), "instances": len(d),
                      "loo_flip": leave_one_out_flips(d)}
    return out


def main(pkg: Path = PKG) -> dict:
    problems = integrity.check_seal(str(pkg))
    if problems:
        raise SystemExit(f"seal check failed: {problems}")
    out_path = pkg / "results" / "extension" / "intervals.json"
    if out_path.exists():
        raise SystemExit(f"refusing to overwrite {out_path}")
    counts = passk.load_counts()
    result = {"resamples": RESAMPLES, "seed": SEED, "margin": MARGIN, "by_actor": {}}
    for actor in (*EVAL_ACTORS, CONTROL_ACTOR):
        result["by_actor"][actor] = {str(k): analyse(counts, actor, k) for k in passk.KS}
    primary = [result["by_actor"][a]["5"][s]["class"] for a in EVAL_ACTORS for s in passk.SETUPS[1:]]
    result["primary"] = {"pairs": len(primary), "resolved": primary.count("resolved"),
                         "tie": primary.count("tie"), "unresolved": primary.count("unresolved")}
    result["positive_control_resolved"] = result["by_actor"][CONTROL_ACTOR]["5"]["atomic-common"]["class"] == "resolved"
    with integrity.open_new(str(out_path)) as f:
        json.dump(result, f, indent=1)
    integrity.append_progress(str(pkg / "results" / "extension" / "progress.jsonl"), {"step": "intervals", "primary": result["primary"]})
    return result


if __name__ == "__main__":
    print(json.dumps(main()["primary"]))
