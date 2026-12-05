"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
INTERVALS = "results/extension/intervals.json"
ACTORS = ("kimi-k2.5", "sonnet4.5", "qwen3-coder-30b")
SETUPS = ("bashonly", "atomic-common", "bash-search", "bash-hypo", "bash-scratchpad", "py-interface")


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def resolve(rel):
    return rel if os.path.isabs(rel) else os.path.join(PKG, rel)


def checked_inputs():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    inputs = {}
    for name in validations:
        with open(os.path.join(PKG, "results", name)) as f:
            rec = json.load(f)
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
            inputs[rel] = digest
    return inputs


def outcome_path(inputs):
    paths = [p for p in inputs if p.endswith("table2/inputs.json")]
    assert len(paths) == 1, "validated outcome file not found"
    return resolve(paths[0])


def build():
    inputs = checked_inputs()
    assert INTERVALS in inputs, "intervals.json is not a validated input"
    with open(os.path.join(PKG, INTERVALS)) as f:
        intervals = json.load(f)
    with open(outcome_path(inputs)) as f:
        rows = json.load(f)["per_instance"]
    with open(os.path.join(PKG, "claims.json")) as f:
        claims = json.load(f)["claims"]
    pairs = []
    for actor in ACTORS:
        for k in ("5", "7", "9"):
            for setup, rec in intervals["by_actor"][actor][k].items():
                pairs.append({"actor": actor, "k": int(k), "setup": setup, "delta": rec["delta"], "ci95": rec["ci95"],
                              "class": rec["class"], "discordant_instances": rec["discordant_instances"], "instances": rec["instances"]})
    runs = {}
    for r in rows:
        runs.setdefault(f"{r['actor']}|{r['setup']}", {})[r["instance"]] = "".join("1" if x else "0" for x in r["resolved_by_repeat"])
    instances = sorted(runs[f"{ACTORS[0]}|bashonly"])
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
        "margin": intervals["margin"],
        "seed": intervals["seed"],
        "resamples": intervals["resamples"],
        "pairs": pairs,
        "instances": instances,
        "runs": {key: [cells[i] for i in instances] for key, cells in sorted(runs.items())},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(data["pairs"]), "pairs", len(data["instances"]), "instances")


if __name__ == "__main__":
    main()
