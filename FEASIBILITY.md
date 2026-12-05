# Feasibility

Checked 2026-12-02 on the CPU-only Apple laptop.

## Tools

- Python 3.12.13 (managed by uv 0.11.31, Homebrew build).
- pytest 8.4.2 (only third-party dependency; the analysis code uses the standard library).
- Lockfile: `environment/uv.lock` (7 packages resolved), project file `environment/pyproject.toml`.

Install commands actually used:

```
cd environment && uv lock && uv sync
```

## Inputs

- `tool-arch-study-data.zip`, 748,538,616 bytes, from Google Drive id 19CFyQoD_gv_VQbn5zjj9y1hi1_I7dxQb, stored at `cache/datasets/tool-arch-study/` (outside the package). sha256 59b0e867bf36c41f330d5eba23d3b91ac5a4fe867aef695ce2502136add5d4b4, equal to the value in the upstream README at commit fd3fbbe111f19afe156942338db2f79dfec4185d.
- Extracted only `data/processed/table2/inputs.json` (402,865 bytes, sha256 a9b753bc784c66a7d44b8437482dc482c4dfb884a0c837e23cbec0ab29bfc106) and `data/processed/table4/inputs.json` (495,236 bytes, sha256 400116597303fceaa1d1156591619b3d67f6e8b276932828ad2f7723b1216e68). The full archive unpacks to 4,801,494,208 bytes in 22,665 files, so it was not unpacked.

## Preflight

- Table 2 input: 1,170 rows = 3 actors by 6 setups by 65 instances, each 10 rollouts, row invariants checked by `src/passk.py`.
- Unit tests: 7 of 7 passed (`environment/.venv/bin/pytest -q -p no:cacheprovider tests`).
- Baseline replay: 0.089 s. Development power check (2,000 resamples, 5 pairs): 0.297 s. The sealed extension (10,000 resamples, 3 actors by 5 pairs by 3 values of k) is estimated at under a minute from those timings; not run.

## Unrun

- Table 4 replay (30 rollouts, BashOnly vs Atomic for 2 actors): schema inspected only (160 run records, 65 tasks). Reading the upstream `scripts/reproduce_table4.py` and writing a replay did not fit the time box.
