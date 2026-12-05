# Claims

Every sentence and number that may appear on the site or in the email. Evidence pointers are JSON pointers into the package's result files. Setup names follow the paper: Atomic is `atomic-common`, NLSearch is `bash-search`, HypoTrack is `bash-hypo` in the result files.

## C1

For Kimi-K2.5 and Sonnet-4.5, 0 of 10 pass^5 differences against BashOnly have a 95 percent paired bootstrap interval that excludes zero, over the paper's 65 instances.

- Label: actual local execution
- Evidence: `results/extension/intervals.json#/primary/resolved`, `results/extension/intervals.json#/primary/pairs`, `results/extension-validation.json#/passed`
- Display values: 0, 10, 5, 95, 65

## C2

None of the 10 is a tie: no interval fits inside the plus or minus 0.03 margin.

- Label: actual local execution
- Evidence: `results/extension/intervals.json#/primary/tie`, `results/extension/intervals.json#/margin`
- Display values: 10, 0.03

## C3

The widest primary gap, Kimi-K2.5 NLSearch minus BashOnly, is -0.031 with interval -0.081 to 0.011.

- Label: actual local execution
- Evidence: `results/extension/intervals.json#/by_actor/kimi-k2.5/5/bash-search/delta`, `results/extension/intervals.json#/by_actor/kimi-k2.5/5/bash-search/ci95`
- Display values: -0.031, -0.081, 0.011

## C4

The primary gap closest to resolving, Sonnet-4.5 HypoTrack minus BashOnly, is +0.020 with interval -0.012 to 0.054.

- Label: actual local execution
- Evidence: `results/extension/intervals.json#/by_actor/sonnet4.5/5/bash-hypo/delta`, `results/extension/intervals.json#/by_actor/sonnet4.5/5/bash-hypo/ci95`
- Display values: +0.020, -0.012, 0.054

## C5

Each of the 10 primary pairs differs on 8 to 15 of the 65 instances.

- Label: actual local execution
- Evidence: `results/extension/intervals.json#/by_actor/kimi-k2.5/5/atomic-common/discordant_instances`, `results/extension/intervals.json#/by_actor/sonnet4.5/5/bash-search/discordant_instances`
- Display values: 10, 8, 15, 65

## C6

Positive control: Qwen3Coder-30B Atomic minus BashOnly at pass^5 is 0.0595 with interval 0.0091 to 0.1192, resolved.

- Label: actual local execution
- Evidence: `results/extension/intervals.json#/by_actor/qwen3-coder-30b/5/atomic-common/delta`, `results/extension/intervals.json#/by_actor/qwen3-coder-30b/5/atomic-common/ci95`, `results/extension/intervals.json#/positive_control_resolved`
- Display values: 5, 0.0595, 0.0091, 0.1192, 30

## C7

At pass^7 and pass^9, all 20 Kimi-K2.5 and Sonnet-4.5 deltas are also unresolved.

- Label: actual local execution
- Evidence: `results/extension/intervals.json#/by_actor/kimi-k2.5/7`, `results/extension/intervals.json#/by_actor/sonnet4.5/9`
- Display values: 7, 9, 20, 2.5, 4.5

## C8

Released-output replay: 54 of 54 Table 2 values match at 3 decimals.

- Label: released-output replay
- Evidence: `results/baseline/table2_replay.json#/verdict/exact_3dp`
- Display values: 54, 2, 3

## C9

A separately written validator passed 18 of 18 checks, rejected 8 of 8 deliberate corruptions and found the same 0 of 10.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/passed`, `results/extension-validation.json#/checks`, `results/extension-validation.json#/corruption_tests`
- Display values: 18, 8, 0, 10

## C10

A clean rerun with the same seed matched 323 of 323 fields exactly.

- Label: clean rerun
- Evidence: `results/rerun.json#/matched`, `results/rerun.json#/byte_identical`
- Display values: 323

## C11

Repository-level clustering over 25 repositories, the 30-rollout Table 4 replay and a different-seed rerun are unrun.

- Label: unrun
- Evidence: `PROTOCOL.md`
- Display values: 25, 30, 4

