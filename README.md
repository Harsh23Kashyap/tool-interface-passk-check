# Can 65 instances rank tool interfaces? A pass^k check on "The Devil Is in the Interface"

This project re-scores the released per-instance outcomes behind Table 2 of "The Devil Is in the Interface" (arXiv 2608.11386v1) and tests whether the paper's pass^k gaps between tool setups are resolved at its sample size. No agent was run here; every number comes from the authors' released outcome file (1,170 rows: 65 SWE-bench Live instances, 6 setups, 3 actor models, 10 rollouts each).

## Question
For Kimi-K2.5 and Sonnet-4.5, does any of the 10 pass^5 differences against BashOnly have a 95 percent paired bootstrap interval that excludes zero at n = 65?

## Finding
- Primary: 0 of 10 Kimi-K2.5 and Sonnet-4.5 pass^5 deltas are resolved, and 0 of 10 are ties at a plus or minus 0.03 margin. The sealed target was 0 to 2 resolved.
- Control beside it: Qwen3Coder-30B Atomic minus BashOnly is 0.0595, interval 0.0091 to 0.1192, resolved by the same method.
- Main limit: unresolved is not equal. The minimum detectable pass^5 effect at n = 65 is about 0.030 to 0.080, and clustering of instances within 25 repositories is not modeled.

## What was done
- Reproduced: Table 2, 54 of 54 values matched at 3 decimals (released-output replay).
- Extended and measured: paired bootstrap over instances (10,000 resamples, seed 116) for 45 deltas at pass^5, pass^7 and pass^9 (actual local execution, sealed in `results/freeze.json` before the run).
- Checked: a separately written validator (18 of 18 checks, 8 of 8 deliberate corruptions rejected) and a clean rerun (323 of 323 fields exact).
- The site (`website/`) shows the 15 pass^5 intervals and a bench of per-instance rollout strips, with an export that `website/tools/check_export.py` recomputes.

## How to run
The data archive is about 749 MB and is not shipped; `environment/README.md` gives the download and sha256. `src/passk.py` reads it from an absolute path set in one line (sealed; change it on another machine only with an amendment). `validate/validate_extension.py` reads it from `../../cache/datasets/tool-arch-study/` relative to the package. The run and baseline scripts write into `results/`; run them in a copy so the first results stay as recorded.

```
cd environment && uv sync && cd ..
environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests
environment/.venv/bin/python scripts/baseline_table2.py
environment/.venv/bin/python scripts/run_extension.py
environment/.venv/bin/python -B validate/validate_extension.py results/extension/intervals.json "$(mktemp -d)/validation.json"
cd website && npm ci && npm run build && npm run check && npm run preview
```

## Evidence labels
released-output replay (Table 2), actual local execution (extension), locally frozen (protocol), separately implemented local validation, clean rerun, locally QA checked (site), awaiting deployment.

## Limits
- The claim covers the paper's 65 instances only; it says the sample cannot rank the setups for the two stronger actors, not that the setups are equal.
- Instances are resampled, rollouts are not; repository clustering is not modeled.
- Agent rollouts and hidden-test labels are taken as released.
- Unrun: repository-level cluster bootstrap, Table 4 replay, different-seed rerun.

## Licenses and credits
Our code is MIT (`LICENSE`). The paper, code and data belong to their authors; the upstream repository has no top-level license, so none of its code is copied here and Eq. 2 is reimplemented. See `DATA_AND_LICENSES.md` and `THIRD_PARTY_NOTICES.md`.

Prepared with AI assistance by Harsh Kashyap. Not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
