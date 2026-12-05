"""Released-output replay of Table 2: recompute all 54 values and compare with the printed ones."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PKG / "src"))
import passk  # noqa: E402

# Printed in arXiv 2608.11386v1 Table 2, order pass^5, pass^7, pass^9.
PRINTED = {
    "qwen3-coder-30b": {"bashonly": (0.046, 0.031, 0.020), "atomic-common": (0.106, 0.097, 0.094),
                        "bash-search": (0.051, 0.039, 0.032), "bash-hypo": (0.040, 0.032, 0.031),
                        "bash-scratchpad": (0.029, 0.021, 0.017), "py-interface": (0.016, 0.006, 0.002)},
    "kimi-k2.5": {"bashonly": (0.290, 0.277, 0.266), "atomic-common": (0.304, 0.289, 0.280),
                  "bash-search": (0.258, 0.246, 0.235), "bash-hypo": (0.282, 0.272, 0.265),
                  "bash-scratchpad": (0.268, 0.257, 0.249), "py-interface": (0.265, 0.256, 0.249)},
    "sonnet4.5": {"bashonly": (0.296, 0.270, 0.252), "atomic-common": (0.313, 0.297, 0.283),
                  "bash-search": (0.314, 0.303, 0.295), "bash-hypo": (0.315, 0.291, 0.271),
                  "bash-scratchpad": (0.279, 0.260, 0.249), "py-interface": (0.283, 0.266, 0.252)},
}


def main() -> None:
    out_dir = PKG / "results" / "baseline"
    out_dir.mkdir(parents=True, exist_ok=True)
    counts = passk.load_counts()
    rows, off_by_one, worse = [], 0, 0
    for actor in passk.ACTORS:
        for setup in passk.SETUPS:
            cell = counts[(actor, setup)]
            if len(cell) != 65 or any(n != 10 for n, _ in cell.values()):
                raise ValueError(f"{actor}/{setup}: expected 65 instances by 10 rollouts")
            for k, printed in zip(passk.KS, PRINTED[actor][setup]):
                ours = passk.mean_passk(cell, k)
                gap = round(abs(round(ours, 3) - printed), 3)
                off_by_one += gap == 0.001
                worse += gap > 0.001
                rows.append({"actor": actor, "setup": setup, "k": k, "ours": ours, "printed": printed, "gap_3dp": gap})
    verdict = {"cells": len(rows), "exact_3dp": len(rows) - off_by_one - worse, "off_by_0.001": off_by_one,
               "worse": worse, "within_tolerance": worse == 0 and off_by_one <= 3}
    with open(out_dir / "table2_replay.json", "x") as f:
        json.dump({"verdict": verdict, "rows": rows}, f, indent=1)
    print(json.dumps(verdict))


if __name__ == "__main__":
    main()
