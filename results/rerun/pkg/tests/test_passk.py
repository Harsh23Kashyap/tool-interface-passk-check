import json
import sys
from pathlib import Path

import pytest

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
sys.path.insert(0, str(PKG / "scripts"))
import passk  # noqa: E402
import run_extension  # noqa: E402


def test_instance_passk_matches_eq2():
    assert passk.instance_passk(10, 10, 5) == 1.0
    assert passk.instance_passk(10, 4, 5) == 0.0
    assert passk.instance_passk(10, 6, 5) == pytest.approx(6 / 252)
    with pytest.raises(ValueError):
        passk.instance_passk(4, 4, 5)


def test_bootstrap_is_deterministic_and_brackets_mean():
    d = [0.0] * 50 + [1.0] * 5 + [-0.5] * 10
    a = passk.bootstrap_ci(d, 500, 7)
    assert a == passk.bootstrap_ci(d, 500, 7)
    assert a[1] <= a[0] <= a[2]


def test_constant_deltas_give_degenerate_interval():
    mean, lo, hi = passk.bootstrap_ci([0.2] * 20, 200, 1)
    assert mean == lo == hi == pytest.approx(0.2)


def test_classify_and_loo():
    assert run_extension.classify(0.001, 0.05) == "resolved"
    assert run_extension.classify(-0.02, 0.02) == "tie"
    assert run_extension.classify(-0.04, 0.02) == "unresolved"
    assert run_extension.leave_one_out_flips([0.0] * 9 + [0.5])
    assert not run_extension.leave_one_out_flips([0.1] * 10)


def test_load_counts_rejects_inconsistent_rows(tmp_path):
    bad = {"per_instance": [{"actor": "a", "setup": "s", "instance": "i", "resolved_by_repeat": [True, False],
                             "n_repeats": 2, "n_pass": 2}]}
    p = tmp_path / "inputs.json"
    p.write_text(json.dumps(bad))
    with pytest.raises(ValueError):
        passk.load_counts(p)


def test_runner_refuses_without_valid_seal(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("x")
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {"PROTOCOL.md": "0" * 64}}))
    with pytest.raises(SystemExit, match="seal check failed"):
        run_extension.main(tmp_path)


def test_runner_refuses_to_overwrite(tmp_path):
    (tmp_path / "results" / "extension").mkdir(parents=True)
    (tmp_path / "results" / "freeze.json").write_text(json.dumps({"files": {}}))
    (tmp_path / "results" / "extension" / "intervals.json").write_text("{}")
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_extension.main(tmp_path)
