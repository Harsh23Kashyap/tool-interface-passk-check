"""Check a comparison record exported from the bench.

Recomputes each pass^k delta from the exported per-instance pass counts (Eq. 2 of the paper: C(c, k) / C(n, k),
averaged over instances), and ties the record to the shipped data by package version, data sha256, claim ids and
the stored pair values. Exit 0 only if every check holds.

Usage: python3 tools/check_export.py <export.json> [path to data.json]
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
TOL = 1e-9


def passk(c, n, k):
    return math.comb(c, k) / math.comb(n, k) if c >= k else 0.0


def main(argv):
    rec = json.load(open(argv[1]))
    data_path = argv[2] if len(argv) > 2 else next(p for p in DEFAULT_DATA if os.path.exists(p))
    data = json.load(open(data_path))
    problems = []
    for key in ("package_version", "data_sha256"):
        if rec.get(key) != data.get(key):
            problems.append(f"{key} does not match the shipped data")
    known = {c["id"] for c in data["claims"]}
    if not rec.get("claim_ids") or not set(rec["claim_ids"]) <= known:
        problems.append("claim ids missing or unknown")
    pairs = {(p["actor"], p["setup"], p["k"]): p for p in data["pairs"]}
    comparisons = rec.get("comparisons", [])
    if not comparisons:
        problems.append("no comparisons in the record")
    for i, cmp in enumerate(comparisons):
        key = (cmp["actor"], cmp["setup"], cmp["k"])
        stored = pairs.get(key)
        if not stored:
            problems.append(f"comparison {i}: unknown pair {key}")
            continue
        base_runs = data["runs"][f"{cmp['actor']}|bashonly"]
        treat_runs = data["runs"][f"{cmp['actor']}|{cmp['setup']}"]
        deltas = []
        for j, inst in enumerate(data["instances"]):
            b, t = base_runs[j], treat_runs[j]
            deltas.append(passk(t.count("1"), len(t), cmp["k"]) - passk(b.count("1"), len(b), cmp["k"]))
        delta = sum(deltas) / len(deltas)
        if abs(delta - stored["delta"]) > TOL or abs(cmp["delta"] - delta) > TOL:
            problems.append(f"comparison {i}: delta {cmp['delta']} does not recompute ({delta})")
        if cmp["ci95"] != stored["ci95"] or cmp["class"] != stored["class"]:
            problems.append(f"comparison {i}: interval or class differs from the shipped data")
        flips = sorted(inst for inst, d in zip(data["instances"], deltas) if d != 0)
        if sorted(cmp.get("discordant", [])) != flips or len(flips) != stored["discordant_instances"]:
            problems.append(f"comparison {i}: discordant instance list does not recompute ({len(flips)} expected)")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(comparisons)} comparisons)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
