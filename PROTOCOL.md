# Protocol: are the small tool-architecture gaps in Table 2 resolved at 65 instances?

## Status at registration

UNRUN; locally frozen on 2026-12-02 by `python3 -m prt seal` (results/freeze.json). The baseline replay and the development-slice power check ran before the seal (BASELINE_FIDELITY.md, results/exposure-ledger.md). The extension has not run.

## Question

For Kimi-K2.5 and Sonnet-4.5, which of the pass^5 differences between each tool architecture and BashOnly in Table 2 of arXiv 2608.11386v1 can the 65-instance sample tell apart from zero?

## Hypothesis

Mechanism: per-instance pass^5 is 0 below 5 of 10 passes, so a delta is carried by the few instances where two setups differ, and resampling instances moves it by more than its size. Prediction: at most 2 of the 10 Kimi and Sonnet pass^5 deltas have a 95 percent paired bootstrap interval that excludes zero, while the Qwen3Coder-30B Atomic delta does.

## Data

Released per-instance outcomes `data/processed/table2/inputs.json` (sha256 a9b753bc784c66a7d44b8437482dc482c4dfb884a0c837e23cbec0ab29bfc106) from `tool-arch-study-data.zip` (sha256 59b0e867bf36c41f330d5eba23d3b91ac5a4fe867aef695ce2502136add5d4b4), stored in the shared cache. 1,170 rows: 3 actors by 6 setups by 65 instances, 10 rollouts each. No license is stated for the data; it is read in place and not redistributed.

## Evaluation cohort

Rule fixed now: all 65 instances for Kimi-K2.5 and Sonnet-4.5, 5 non-baseline setups each, so 10 paired comparisons. Development slice used before the seal: Qwen3Coder-30B only (390 of 1,170 rows), which stays in the run as the positive control and is not counted in the primary endpoint. The 65 instances are the smallest cohort that answers the question, because the question is about the paper's own sample; a subset would answer a different question. The precision floor is Monte Carlo error on the interval ends: at 10,000 resamples the 2.5th percentile is estimated from 250 resamples in the tail, and on the development slice 3 seeds at 10,000 resamples moved any interval end by at most 0.0007 across the 5 Qwen pairs, far below the 0.03 margin.

## Methods

`scripts/run_extension.py` using `src/passk.py`: per-instance pass^k by Eq. 2, per-instance paired delta (setup minus BashOnly, same instance), percentile bootstrap over instances with replacement, 10,000 resamples, seed 116, for k = 5, 7, 9, all 3 actors. Each interval is classed `resolved` (excludes zero), `tie` (inside -0.03 to +0.03) or `unresolved` (neither).

## Control

Positive control: Qwen3Coder-30B Atomic vs BashOnly at pass^5, the largest gap in the paper (printed +0.059), which resolved on the development slice (interval 0.008 to 0.118, 2,000 resamples). The comparison for each delta is the same actor's BashOnly on the same 65 instances, which is the strongest equally informed reference: it uses the same instances, rollouts and scoring.

## Primary endpoint

Count of the 10 Kimi and Sonnet pass^5 deltas classed `resolved`. Target: 0 to 2 supports the hypothesis; 5 to 10 refutes it; 3 or 4 is inconclusive.

## Analysis plan

- Independent unit: the SWE-bench Live instance (65 per actor); rollouts are nested in instances and are not resampled separately.
- Clustering: instances come from 25 repositories (at most 5 each). The primary analysis resamples instances; repository-level resampling is unrun (the repository of each instance is in its id but was not parsed before the seal).
- Minimum detectable effect: on the development slice the pass^5 delta at 80 percent power and n = 65 is 0.030 to 0.080 across 5 pairs (2.8 times the delta standard deviation over the square root of 65).
- Discordant-pair floor: a delta with fewer than 5 discordant instances of 65 is reported but flagged as resting on too few instances to read.
- Equivalence margin for a tie: 0.03, set from the smallest development-slice minimum detectable effect (0.030).
- Seeds: 116 for every interval.
- Inconclusive: a primary count of 3 or 4, or a positive control that is not `resolved` (which voids the run instead).
- Design change at the power check: none to the cohort; the tie margin and discordant floor were added after the check showed the minimum detectable effect is about 0.03, before the seal.

## Secondary measures

- The same classes at pass^7 and pass^9.
- Discordant instance count per pair (mechanism check: the hypothesis predicts few discordant instances for the small deltas).
- Leave-one-instance-out: whether dropping the single instance with the largest same-sign contribution zeroes or flips the delta.

## Costs

CPU only. Estimated under 1 minute (the development check took 0.297 s for 5 intervals at 2,000 resamples; the run is 45 intervals at 10,000). No downloads beyond the cached archive.

## Rerun tolerance

The method is deterministic for a fixed seed: a clean rerun must reproduce every interval end and class exactly. A rerun with a different seed must keep every class except where an interval end sits within 0.001 of zero or of the margin.

## Failure handling

The runner stops if the seal check fails or the output exists. A failed attempt keeps its log; a fix is recorded as AMENDMENT-1.md with a new run directory. If the positive control is not `resolved`, the run is reported as void, not as support or refutation.

## Validation scope

Validated here: Eq. 2 against hand values, bootstrap determinism, the class rule, row invariants and the runner's refusals (7 unit tests), plus the 54 of 54 baseline match. Not validated: the agent rollouts themselves, the hidden-test resolution labels and the i.i.d. rollout assumption; those come from the authors' released outcomes.

## Unrun

- The extension itself: `cd <workspace>/toolkit && python3 -m prt heavy -- ./environment/.venv/bin/python ./scripts/run_extension.py`
- Repository-level cluster bootstrap (25 repositories): not implemented.
- Table 4 (30-rollout) replay and the binomial overdispersion check: not implemented.
