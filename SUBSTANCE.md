# Substance

## What an expert learns

At the paper's 65 instances, the Qwen3Coder-30B Atomic gain resolves (0.0595, interval 0.0091 to 0.1192), but 0 of 10 Kimi-K2.5 and Sonnet-4.5 pass^5 architecture gaps against BashOnly do, and none is a tie at a 0.03 margin, so the Table 2 orderings for the two stronger actors are not evidence of a ranking.

## Strongest objection

Unresolved is not the same as equal: with a minimum detectable pass^5 effect of about 0.030 to 0.080 at n = 65, a real gap of 0.02 to 0.03 would usually be missed, so this says the sample is too small to rank the stronger actors, not that the architecture does not matter for them. The bootstrap also ignores clustering of instances within 25 repositories and the paper's own 30-rollout Table 4, both unrun here.

## Auditor verdict

Accept. All 11 claims in claims.json trace to the result or protocol file they cite, and the values at those pointers match the display values (checked by script, 2026-12-02). The separation scan passes, and the privacy scan on PUBLIC_RELEASE passes after one fix (the professor's email removed from SELECTION.md). The validator agrees on all 45 deltas and the clean rerun matched 323 of 323 fields. The finding is narrow but honest: it says the 65-instance sample cannot rank the setups for the two stronger actors, and it states the clustering limit. One hold remains, and it is not a research problem: per-instance values from the unlicensed outcome file ship in results/ and website data.json, so the package is not cleared for public release until Harsh decides as DATA_AND_LICENSES.md asks.

