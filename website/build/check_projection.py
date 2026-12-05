"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    with open(DIST) as f:
        shipped = json.load(f)
    fresh = project_data.build()
    problems = []
    for key in sorted(set(shipped) | set(fresh)):
        if key not in shipped or key not in fresh:
            problems.append(f"field {key} present on one side only")
        elif shipped[key] != fresh[key]:
            problems.append(f"field {key} differs from the validated results")
    claims = {c["id"]: c for c in json.load(open(os.path.join(project_data.PKG, "claims.json")))["claims"]}
    for c in shipped.get("claims", []):
        src = claims.get(c["id"])
        if not src or src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    for p in shipped.get("pairs", []):
        if not (p["ci95"][0] <= p["delta"] <= p["ci95"][1]):
            problems.append(f"pair {p['actor']} {p['setup']} k={p['k']}: delta outside its interval")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(shipped.get('pairs', []))} pairs, {len(shipped.get('runs', {}))} run cells)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
