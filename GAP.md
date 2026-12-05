# Gap

## Demonstrated

The paper (arXiv 2608.11386v1, COLM 2026) runs a coding agent under 6 tool architectures of matched capability, with 3 actor models, on 65 SWE-bench Live instances by 10 rollouts each. Table 2 reports pass^k (Appendix A, Eq. 2) for k = 5, 7, 9. The headline: for Qwen3Coder-30B, Atomic tools raise pass^9 from 0.020 to 0.094 (the "up to 4.7x" in the abstract). For Kimi-K2.5 and Sonnet-4.5 the gaps between architectures are small: Kimi Atomic minus BashOnly is +0.014 at pass^5, and several Sonnet setups sit within 0.02 of BashOnly. The pass^k reading as a probability assumes i.i.d. rollouts. Table 4 repeats BashOnly vs Atomic with 30 rollouts for the two open-weight actors only.

## Reproducible here

All of Table 2 from the released per-instance outcomes: 54 of 54 values matched at 3 decimals (BASELINE_FIDELITY.md, released-output replay). No agent rollouts can be run here: the study needs 11,700 agent trajectories from 3 LLM actors, which is outside a CPU laptop and the free-tools rule. Every analysis in this package re-scores released outcomes.

## Weakness

Table 2 and Table 4 print no confidence intervals for pass^k or for the deltas. With 65 instances, a per-instance pass^5 value is 0 for any instance with fewer than 5 of 10 passes, so a delta is carried by the few instances where the two setups differ. On the development slice (Qwen only), Atomic vs BashOnly differs on 10 of 65 instances, and the minimum detectable pass^5 delta at 80 percent power is 0.030 to 0.080 across the 5 pairs (results/dev/power_check.json). By the printed values, 9 of the 10 Kimi and Sonnet pass^5 deltas against BashOnly are under 0.030 in absolute size (the exception is Kimi NLSearch, -0.031), so whether those orderings are resolved at n = 65 is open.

## Prior work

The paper itself partly addresses repeat noise: Table 4 reruns BashOnly vs Atomic with 30 rollouts for 2 actors and reports the same sign. It does not resample instances, so uncertainty from the choice of 65 instances is not reported. At quick depth no literature search was run, so whether later work gives intervals for this table is not known.

## Outcomes

- Useful: per-pair 95 percent intervals that say which of the 10 Kimi and Sonnet orderings against BashOnly are resolved, which are ties within a stated margin, and which the data cannot decide, with the Qwen Atomic gap as a positive control.
- Tie: most intervals neither exclude zero nor fit inside the margin. That still says the small-delta rankings are not evidence, but gives no tie claim.
- Failure: the positive control (Qwen Atomic vs BashOnly at pass^5) does not come out resolved under the sealed settings, which would mean the method is too blunt to read anything.
