"""Separate validator for results/extension/intervals.json.

Built from the raw per-instance outcomes, PROTOCOL.md and Eq. 2 of arXiv 2608.11386v1
(per-instance pass^k = C(c, k) / C(n, k), averaged over instances). It does not import the
producer code. Usage: python3 validate/validate_extension.py [intervals.json] [record.json]
"""

from __future__ import annotations

import copy
import gzip
import hashlib
import json
import random
import sys
from math import comb
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
DATA = PKG.parents[1] / "cache/datasets/tool-arch-study/data/processed/table2/inputs.json"
DATA_SHA = "a9b753bc784c66a7d44b8437482dc482c4dfb884a0c837e23cbec0ab29bfc106"
BASE = "bashonly"
OTHERS = ["atomic-common", "bash-search", "bash-hypo", "bash-scratchpad", "py-interface"]
PRIMARY_ACTORS = ["kimi-k2.5", "sonnet4.5"]
CONTROL = ("qwen3-coder-30b", "5", "atomic-common")
KS = ["5", "7", "9"]
MARGIN = 0.03
N_INSTANCES = 65
# Own bootstrap uses a different seed, so interval ends are compared within Monte Carlo error.
VALIDATOR_SEED = 2608
VALIDATOR_RESAMPLES = 10000
# 0.006 at first; a dry run put Qwen atomic pass^9 outside it, and seeds 1 to 3 moved that upper end
# by up to 0.0077 (6 discordant instances give a lumpy bootstrap), so the bound is 0.01.
CI_TOL = 0.01
NEAR = 0.001
EXACT_TOL = 1e-12


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def per_instance(n: int, c: int, k: int) -> float:
    return comb(c, k) / comb(n, k)


def table(rows: list[dict]) -> dict:
    t: dict = {}
    for r in rows:
        t.setdefault(r["actor"], {}).setdefault(r["setup"], {})[r["instance"]] = r
    return t


def class_of(lo: float, hi: float) -> str:
    if lo > 0 or hi < 0:
        return "resolved"
    if lo > -MARGIN and hi < MARGIN:
        return "tie"
    return "unresolved"


def near_boundary(x: float) -> bool:
    return min(abs(x), abs(abs(x) - MARGIN)) <= NEAR


def own_ci(d: list[float], rng: random.Random) -> tuple[float, float]:
    n = len(d)
    ms = sorted(sum(rng.choice(d) for _ in range(n)) / n for _ in range(VALIDATOR_RESAMPLES))
    return ms[int(0.025 * VALIDATOR_RESAMPLES)], ms[int(0.975 * VALIDATOR_RESAMPLES) - 1]


def loo_flip(d: list[float]) -> bool:
    s = sum(d)
    if s == 0:
        return True
    drop = max(d) if s > 0 else min(d)
    rest = s - drop
    return rest == 0 or (rest > 0) != (s > 0)


def recompute(rows: list[dict], with_ci: bool = True) -> dict:
    t = table(rows)
    rng = random.Random(VALIDATOR_SEED)
    out: dict = {}
    for actor in sorted(t):
        ids = sorted(t[actor][BASE])
        for k in KS:
            for s in OTHERS:
                d = [per_instance(t[actor][s][i]["n_repeats"], sum(map(bool, t[actor][s][i]["resolved_by_repeat"])), int(k))
                     - per_instance(t[actor][BASE][i]["n_repeats"], sum(map(bool, t[actor][BASE][i]["resolved_by_repeat"])), int(k))
                     for i in ids]
                rec = {"delta": sum(d) / len(d), "instances": len(d), "discordant_instances": sum(x != 0 for x in d), "loo_flip": loo_flip(d)}
                if with_ci:
                    rec["ci95"] = own_ci(d, rng)
                out[(actor, k, s)] = rec
    return out


def check_rows(rows: list[dict]) -> list[tuple[str, bool, str]]:
    checks = []
    bad = [r for r in rows if len(r["resolved_by_repeat"]) != r["n_repeats"] or sum(map(bool, r["resolved_by_repeat"])) != r["n_pass"]]
    checks.append(("row invariants (n_pass, n_repeats)", not bad, f"{len(bad)} of {len(rows)} rows inconsistent"))
    keys = [(r["actor"], r["setup"], r["instance"]) for r in rows]
    checks.append(("no duplicate rows", len(set(keys)) == len(keys), f"{len(keys)} rows, {len(set(keys))} unique"))
    t = table(rows)
    sets = {(a, s): frozenset(t[a][s]) for a in t for s in t[a]}
    same = len(set(sets.values())) == 1
    checks.append(("split: one 65-instance cohort shared by all 18 cells", same and len(sets) == 18 and all(len(v) == N_INSTANCES for v in sets.values()),
                   f"{len(sets)} cells, sizes {sorted({len(v) for v in sets.values()})}, identical={same}"))
    checks.append(("1,170 rows", len(rows) == 1170, f"{len(rows)} rows"))
    return checks


def check_intervals(res: dict, ref: dict, printed: dict) -> list[tuple[str, bool, str]]:
    checks = []
    ba = res.get("by_actor", {})
    want_keys = {(a, k, s) for (a, k, s) in ref}
    have = {(a, k, s) for a in ba for k in ba[a] for s in ba[a][k]}
    checks.append(("membership: 3 actors by 3 k by 5 setups", have == want_keys and len(have) == 45, f"{len(have)} of 45 records, extra {sorted(have - want_keys)[:3]}, missing {sorted(want_keys - have)[:3]}"))
    checks.append(("protocol constants", res.get("resamples") == 10000 and res.get("seed") == 116 and res.get("margin") == MARGIN,
                   f"resamples {res.get('resamples')}, seed {res.get('seed')}, margin {res.get('margin')}"))
    bad_delta, bad_count, bad_loo, bad_ci, bad_class, class_diff_near, bad_print = [], [], [], [], [], [], []
    for key in sorted(have & want_keys):
        a, k, s = key
        r, q = ba[a][k][s], ref[key]
        if abs(r["delta"] - q["delta"]) > EXACT_TOL:
            bad_delta.append(key)
        if r["instances"] != q["instances"] or r["discordant_instances"] != q["discordant_instances"]:
            bad_count.append(key)
        if r["loo_flip"] != q["loo_flip"]:
            bad_loo.append(key)
        lo, hi = r["ci95"]
        if not (lo <= r["delta"] <= hi) or abs(lo - q["ci95"][0]) > CI_TOL or abs(hi - q["ci95"][1]) > CI_TOL:
            bad_ci.append(key)
        if r["class"] != class_of(lo, hi):
            bad_class.append(key)
        elif class_of(*q["ci95"]) != r["class"]:
            (class_diff_near if (near_boundary(lo) or near_boundary(hi)) else bad_class).append(key)
        pk = (a, s, int(k))
        if pk in printed and (a, BASE, int(k)) in printed and abs(r["delta"] - (printed[pk] - printed[(a, BASE, int(k))])) > 0.0011:
            bad_print.append(key)
    max_gap = max((max(abs(ba[a][k][s]["ci95"][0] - ref[(a, k, s)]["ci95"][0]), abs(ba[a][k][s]["ci95"][1] - ref[(a, k, s)]["ci95"][1]))
                   for (a, k, s) in have & want_keys), default=0.0)
    checks.append(("delta recomputed from raw rows by Eq. 2", not bad_delta, f"{len(bad_delta)} of {len(have)} differ: {bad_delta[:3]}"))
    checks.append(("instance and discordant counts", not bad_count, f"{len(bad_count)} of {len(have)} differ: {bad_count[:3]}"))
    checks.append(("leave-one-out flag", not bad_loo, f"{len(bad_loo)} of {len(have)} differ: {bad_loo[:3]}"))
    checks.append(("interval contains delta and matches own bootstrap within 0.01", not bad_ci, f"{len(bad_ci)} of {len(have)} off: {bad_ci[:3]}; largest end gap {max_gap:.4f}"))
    checks.append(("class follows the protocol rule and own interval", not bad_class,
                   f"{len(bad_class)} wrong; {len(class_diff_near)} differ only at an end within 0.001 of 0 or the margin: {class_diff_near}"))
    checks.append(("delta equals printed Table 2 difference within rounding", not bad_print, f"{len(bad_print)} of {len(have)} off: {bad_print[:3]}"))
    try:
        cls = [ba[a]["5"][s]["class"] for a in PRIMARY_ACTORS for s in OTHERS]
        recount = {"pairs": len(cls), "resolved": cls.count("resolved"), "tie": cls.count("tie"), "unresolved": cls.count("unresolved")}
        own = [class_of(*ref[(a, "5", s)]["ci95"]) for a in PRIMARY_ACTORS for s in OTHERS]
        checks.append(("primary endpoint recount", res.get("primary") == recount and recount["resolved"] == own.count("resolved"),
                       f"reported {res.get('primary')}, recount {recount}, own-bootstrap resolved {own.count('resolved')} of 10"))
        ctrl = ba[CONTROL[0]][CONTROL[1]][CONTROL[2]]["class"] == "resolved"
        checks.append(("positive control flag", res.get("positive_control_resolved") is ctrl and class_of(*ref[(CONTROL[0], CONTROL[1], CONTROL[2])]["ci95"]) == "resolved",
                       f"reported {res.get('positive_control_resolved')}, recomputed {ctrl}"))
        checks.append(("primary pairs exclude the development-slice actor", set(PRIMARY_ACTORS).isdisjoint({CONTROL[0]}) and recount["pairs"] == 10, "qwen3-coder-30b not in the 10 primary pairs"))
    except (KeyError, TypeError) as exc:
        checks.append(("primary endpoint recount", False, f"missing field {exc}"))
    return checks


def printed_values() -> dict:
    rows = json.loads((PKG / "results/baseline/table2_replay.json").read_text())["rows"]
    return {(r["actor"], r["setup"], r["k"]): r["printed"] for r in rows}


def run_all(res: dict, rows: list[dict], ref: dict, printed: dict) -> list[tuple[str, bool, str]]:
    return check_rows(rows) + check_intervals(res, ref, printed)


def corruptions(res: dict, rows: list[dict]) -> list[tuple[str, dict, list[dict]]]:
    out = []
    c = copy.deepcopy(res)
    p = c["by_actor"]["kimi-k2.5"]["5"]
    p["atomic-common"], p["bash-search"] = p["bash-search"], p["atomic-common"]
    out.append(("reorder: swap two setup records (kimi pass^5)", c, rows))
    c = copy.deepcopy(res)
    c["by_actor"]["sonnet4.5"]["5"]["bash-hypo"]["delta"] += 0.01
    out.append(("score change: delta +0.01 (sonnet bash-hypo pass^5)", c, rows))
    c = copy.deepcopy(res)
    c["by_actor"]["sonnet4.5"]["5"]["py-interface"]["ci95"][0] = 0.002
    out.append(("score change: interval end moved above zero", c, rows))
    c = copy.deepcopy(res)
    del c["by_actor"]["kimi-k2.5"]["7"]["py-interface"]
    out.append(("membership change: one pair record removed", c, rows))
    r2 = [r for r in rows if not (r["actor"] == "kimi-k2.5" and r["instance"] == rows[0]["instance"])]
    out.append(("membership change: one instance dropped from one actor's raw rows", res, r2))
    c = copy.deepcopy(res)
    c["by_actor"]["kimi-k2.5"]["5"]["bash-search"]["class"] = "resolved"
    c["primary"] = {"pairs": 10, "resolved": 1, "tie": 0, "unresolved": 9}
    out.append(("label flip: unresolved to resolved with a consistent primary count", c, rows))
    r3 = copy.deepcopy(rows)
    i = next(j for j, r in enumerate(r3) if r["actor"] == "sonnet4.5" and r["setup"] == BASE and 5 <= r["n_pass"] < 10)
    flip = r3[i]["resolved_by_repeat"].index(False)
    r3[i]["resolved_by_repeat"][flip] = True
    r3[i]["n_pass"] += 1
    out.append(("label flip: one raw rollout False to True", res, r3))
    c = copy.deepcopy(res)
    c["positive_control_resolved"] = not c["positive_control_resolved"]
    out.append(("label flip: positive control flag", c, rows))
    return out


def main() -> int:
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else PKG / "results/extension/intervals.json"
    record = Path(sys.argv[2]) if len(sys.argv) > 2 else PKG / "results/extension-validation.json"
    if record.exists():
        raise SystemExit(f"refusing to overwrite {record}")
    data_sha, target_sha = sha256(DATA), sha256(target)
    rows = json.loads(DATA.read_text())["per_instance"]
    res = json.loads(target.read_text())
    receipt = json.loads(gzip.open(PKG / "results/extension/receipt-extension.json.gz").read())
    printed = printed_values()
    ref = recompute(rows)
    checks = [("input hash matches PROTOCOL.md", data_sha == DATA_SHA, data_sha),
              ("receipt records the same input hash", str(DATA) in receipt.get("input_sha256", {}) and receipt["input_sha256"][str(DATA)] == DATA_SHA, "receipt-extension.json.gz"),
              ("receipt exit code 0", receipt.get("returncode") == 0, str(receipt.get("returncode")))]
    checks += run_all(res, rows, ref, printed)
    tests = []
    for name, cres, crows in corruptions(res, rows):
        cref = ref if crows is rows else recompute(crows, with_ci=False)
        if crows is not rows:
            for key in cref:
                cref[key]["ci95"] = ref[key]["ci95"] if key in ref else (0.0, 0.0)
        failed = [n for n, ok, _ in run_all(cres, crows, cref, printed) if not ok]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    passed = all(ok for _, ok, _ in checks)
    primary = res.get("primary", {})
    out = {"validator": "validate/validate_extension.py",
           "inputs": {str(target.relative_to(PKG)) if target.is_relative_to(PKG) else str(target): target_sha, str(DATA): data_sha},
           "passed": passed,
           "checks": [{"name": n, "ok": ok, "detail": d} for n, ok, d in checks],
           "corruption_tests": tests,
           "recomputed": {"primary_endpoint": sum(class_of(*ref[(a, "5", s)]["ci95"]) == "resolved" for a in PRIMARY_ACTORS for s in OTHERS),
                          "primary_endpoint_reported": primary.get("resolved"),
                          "positive_control_delta": ref[CONTROL]["delta"],
                          "positive_control_own_ci95": list(ref[CONTROL]["ci95"]),
                          "validator_seed": VALIDATOR_SEED, "validator_resamples": VALIDATOR_RESAMPLES}}
    with open(record, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({"passed": passed, "failed": [n for n, ok, _ in checks if not ok], "corruptions_rejected": sum(t["rejected"] for t in tests), "of": len(tests)}))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
