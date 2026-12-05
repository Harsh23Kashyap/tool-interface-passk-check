# Ideas

## Candidates

1. Paired instance bootstrap intervals for every Table 2 delta against BashOnly, with leave-one-instance-out checks. Uses only the released 1,170 outcome rows. Chosen.
2. Repeat-level check of the i.i.d. assumption: use the 30-rollout Table 4 data to test whether per-instance pass counts are overdispersed against a binomial with a shared rate, which would mean pass^k from 10 rollouts is biased. Feasible from released data, but it covers 2 actors by 2 setups only, and the Table 4 schema was not checked in this stage.
3. Ranking stability: bootstrap the full 6-setup ranking per actor and report how often each setup lands first. Overlaps with candidate 1 and harder to state as a single endpoint.

## Novelty check

Not searched (quick depth). Closest paper met in the reading: the studied paper itself (arXiv 2608.11386v1), whose Table 4 checks repeat noise for BashOnly vs Atomic at 30 rollouts but does not report intervals over instances. SWE-bench Live (Zhang et al., 2025), the benchmark behind the data, was cited in the reading but not opened.

## Chosen hypothesis

Mechanism: per-instance pass^5 is 0 unless an instance passes at least 5 of 10 rollouts, so the delta between two setups depends on the few instances where they differ. When those discordant instances are few, resampling instances moves the delta by more than its size.

Hypothesis: for Kimi-K2.5 and Sonnet-4.5, at most 2 of the 10 pass^5 deltas against BashOnly (5 setups by 2 actors) have a 95 percent paired bootstrap interval that excludes zero, while the Qwen Atomic delta (positive control) does exclude zero.

Outcomes that can be told apart: 0 to 2 resolved supports the hypothesis; 5 or more resolved refutes it; 3 or 4 is inconclusive. A control that is not resolved voids the run.
