# Baseline fidelity

Written 2026-12-02 before the baseline ran. Evidence label for the baseline: released-output replay.

## Reported

Table 2 of arXiv 2608.11386v1 (Section 3): pass^5, pass^7 and pass^9 for 6 tool architectures by 3 actors, each value the mean over 65 SWE-bench Live instances of C(c, k) / C(10, k), where c is the number of resolved rollouts out of 10 (Appendix A, Eq. 2). That is 54 printed values, each to 3 decimals. The values are copied in private/notes/reading-notes.md from the PDF.

## Ours

- Input: the authors' released per-instance outcomes, `data/processed/table2/inputs.json` from `tool-arch-study-data.zip` (zip sha256 59b0e867bf36c41f330d5eba23d3b91ac5a4fe867aef695ce2502136add5d4b4, matched the README on 2026-12-02; inputs.json sha256 a9b753bc784c66a7d44b8437482dc482c4dfb884a0c837e23cbec0ab29bfc106). 1,170 rows = 3 actors by 6 setups by 65 instances, each with 10 rollouts.
- Code: `src/passk.py`, a fresh implementation of Eq. 2 written from the paper. The upstream script has no license, so it is not used or copied; it was read only.
- No agent rollouts are run and nothing is retrained. The check is whether our pipeline reproduces the printed table from the released outcomes.
- This uses every row of the released Table 2 data. The point estimates are already public in the paper, so replaying them exposes nothing new; the exposure is logged in results/exposure-ledger.md.

## Tolerance

Set before running: every one of the 54 recomputed values, rounded to 3 decimals, must equal the printed value, allowing a difference of at most 0.001 for at most 3 of 54 cells (rounding at a half). Any larger gap, or more than 3 off-by-0.001 cells, counts as a fidelity failure, and the study stops to find the cause before any extension.

## Verdict

Within tolerance. Run 2026-12-02, `scripts/baseline_table2.py`, 0.089 s, receipt `results/baseline/receipt-table2.json.gz`, output `results/baseline/table2_replay.json`. All 54 of 54 recomputed values equal the printed values at 3 decimals; 0 cells off by 0.001. The two printed deltas that looked like rounding quirks are explained: Qwen Atomic pass^5 delta is 0.0595 unrounded (printed +0.059) and Kimi NLSearch pass^5 delta is -0.0313 (printed -0.031), so the paper computed deltas before rounding. Evidence label: released-output replay. Table 4 (30 repeats) was not replayed in this stage (see FEASIBILITY.md, Unrun).
