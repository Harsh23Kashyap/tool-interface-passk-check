"""pass^k from per-instance rollout counts (arXiv 2608.11386, Appendix A, Eq. 2) and a paired instance bootstrap."""

from __future__ import annotations

import json
import math
import random
from pathlib import Path

DATA_ROOT = Path("../../cache/datasets/tool-arch-study/data/processed")
TABLE2 = DATA_ROOT / "table2" / "inputs.json"
ACTORS = ("qwen3-coder-30b", "kimi-k2.5", "sonnet4.5")
SETUPS = ("bashonly", "atomic-common", "bash-search", "bash-hypo", "bash-scratchpad", "py-interface")
KS = (5, 7, 9)


def instance_passk(n: int, c: int, k: int) -> float:
    if k > n:
        raise ValueError("k exceeds the number of rollouts")
    return math.comb(c, k) / math.comb(n, k) if c >= k else 0.0


def load_counts(path: Path = TABLE2) -> dict[tuple[str, str], dict[str, tuple[int, int]]]:
    """Map (actor, setup) to {instance: (n_repeats, n_pass)}, checking the row invariants."""
    rows = json.loads(Path(path).read_text())["per_instance"]
    out: dict[tuple[str, str], dict[str, tuple[int, int]]] = {}
    for r in rows:
        if r["n_pass"] != sum(bool(x) for x in r["resolved_by_repeat"]) or len(r["resolved_by_repeat"]) != r["n_repeats"]:
            raise ValueError(f"inconsistent row {r['actor']}/{r['setup']}/{r['instance']}")
        cell = out.setdefault((r["actor"], r["setup"]), {})
        if r["instance"] in cell:
            raise ValueError(f"duplicate row {r['actor']}/{r['setup']}/{r['instance']}")
        cell[r["instance"]] = (r["n_repeats"], r["n_pass"])
    return out


def mean_passk(cell: dict[str, tuple[int, int]], k: int, instances: list[str] | None = None) -> float:
    ids = instances if instances is not None else sorted(cell)
    return sum(instance_passk(*cell[i], k) for i in ids) / len(ids)


def paired_deltas(base: dict, treat: dict, k: int) -> list[float]:
    if set(base) != set(treat):
        raise ValueError("instance sets differ")
    return [instance_passk(*treat[i], k) - instance_passk(*base[i], k) for i in sorted(base)]


def bootstrap_ci(deltas: list[float], resamples: int, seed: int, level: float = 0.95) -> tuple[float, float, float]:
    """Percentile CI for the mean of paired per-instance deltas, resampling instances with replacement."""
    rng = random.Random(seed)
    n = len(deltas)
    means = sorted(sum(deltas[rng.randrange(n)] for _ in range(n)) / n for _ in range(resamples))
    lo = means[int(math.floor((1 - level) / 2 * resamples))]
    hi = means[int(math.ceil((1 + level) / 2 * resamples)) - 1]
    return sum(deltas) / n, lo, hi


def discordant(deltas: list[float]) -> int:
    return sum(1 for d in deltas if d != 0.0)
