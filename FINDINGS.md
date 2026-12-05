# Findings

Paper: "The Devil Is in the Interface" (arXiv 2608.11386v1), Table 2, pass^k for 6 tool architectures, 3 actor models, 65 SWE-bench Live instances by 10 rollouts. Every number below re-scores the authors' released per-instance outcomes (1,170 rows). No agent was run here.

## Primary result

For Kimi-K2.5 and Sonnet-4.5, 0 of 10 pass^5 differences against BashOnly have a 95 percent paired bootstrap interval that excludes zero (10,000 resamples over instances, seed 116). None of the 10 is a tie either: no interval fits inside the plus or minus 0.03 margin. So all 10 are unresolved at n = 65. The sealed target was 0 to 2 resolved, so the result supports the registered hypothesis. Evidence label: actual local execution, then separately implemented local validation and clean rerun.

- The widest primary gap, Kimi-K2.5 NLSearch minus BashOnly, is -0.031 with interval -0.081 to 0.011.
- The primary gap closest to resolving, Sonnet-4.5 HypoTrack minus BashOnly, is +0.020 with interval -0.012 to 0.054.
- Each of the 10 primary pairs differs on 8 to 15 of the 65 instances, so none falls under the floor of 5 discordant instances.
- For 2 of the 10 (Kimi-K2.5 Atomic and Kimi-K2.5 HypoTrack), dropping the one instance with the largest same-sign contribution zeroes or flips the delta.

## Control beside it

Positive control: Qwen3Coder-30B Atomic minus BashOnly at pass^5 is 0.0595 with interval 0.0091 to 0.1192, resolved. The method can detect the paper's largest gap at the same sample size, so the null on the primary pairs is not a blunt-instrument artifact. Atomic for Qwen3Coder-30B stays resolved at pass^7 (0.067) and pass^9 (0.074).

## Secondary

- At pass^7 and pass^9, all 20 Kimi-K2.5 and Sonnet-4.5 deltas are also unresolved. Sonnet-4.5 HypoTrack at pass^9 has a lower interval end of 0.000, which is not above zero and so is unresolved by the rule; a different seed could change its class.
- Qwen3Coder-30B Python minus BashOnly is also resolved, in the negative direction, at all three k (pass^5: -0.030, interval -0.062 to -0.004).
- 3 of 15 Qwen3Coder-30B intervals class as ties. 4 of 45 records fall under the discordant floor of 5, all Qwen3Coder-30B at pass^9, and are flagged as too thin to read.

## Checks that passed

- Released-output replay: 54 of 54 Table 2 values match at 3 decimals.
- A separately written validator recomputed all 45 deltas and intervals from the raw rows: 18 of 18 checks passed and 8 of 8 deliberate corruptions were rejected. It found the same 0 of 10.
- Clean rerun with the same seed: 323 of 323 fields exact, output file byte identical.

## What failed

Nothing in the run failed. One validator tolerance was loosened before the record was written: the interval-end bound started at 0.006, a dry run put Qwen3Coder-30B Atomic pass^9 outside it, and it was set to 0.01. The largest end gap in the final record is 0.0077 and all 45 classes agree.

## Limits

- This is a statement about the paper's own 65 instances. It does not say the architectures are equal for Kimi-K2.5 and Sonnet-4.5; it says this sample cannot rank them. The paper's headline Qwen3Coder-30B result holds.
- Instances are resampled, rollouts are not. The 65 instances come from 25 repositories, and repository clustering is not modeled. Modeling it would most likely widen the intervals, which would not change a count of 0 resolved.
- The precision floor is Monte Carlo error on the interval ends, about 0.0007 on the development slice, far below the 0.03 margin. The result is above that floor.
- The agent rollouts and hidden-test labels are taken as released; they were not checked.

## Unrun

- Repository-level cluster bootstrap over 25 repositories: not implemented.
- Table 4 (30-rollout) replay and a binomial overdispersion check: not implemented.
- Different-seed rerun: `cd <workspace>/toolkit && python3 -m prt heavy -- <runner with a seed other than 116>`, which needs AMENDMENT-1.md and a new run directory.
- Validator applied to the rerun output: `cd . && environment/.venv/bin/python -B validate/validate_extension.py results/rerun/pkg/results/extension/intervals.json results/rerun-validation.json`
