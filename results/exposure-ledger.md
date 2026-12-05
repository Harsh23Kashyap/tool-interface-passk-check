# Exposure ledger

What data I saw before the seal, and how.

| Date | Data | Rows seen | What was computed | Why it does not bias the endpoint |
| --- | --- | --- | --- | --- |
| 2026-12-02 | Table 2 inputs, all 3 actors | 1,170 of 1,170 | Mean pass^5, pass^7, pass^9 per actor and setup (baseline replay) | The same point estimates are printed in the paper; no intervals were computed |
| 2026-12-02 | Table 2 inputs, Qwen3Coder-30B only (development slice) | 390 of 1,170 | Paired bootstrap pass^5 intervals (2,000 resamples), discordant counts, minimum detectable effect, all 5 pairs | Qwen is the positive control, not part of the primary endpoint |
| 2026-12-02 | Table 2 inputs, Qwen3Coder-30B only | 390 of 1,170 | Interval ends at 10,000 resamples for 3 seeds, to size Monte Carlo error | Qwen only; control actor |
| 2026-12-02 | Table 4 inputs | first record printed only | Schema inspection | Not used by the endpoint |

No interval, discordant count or leave-one-out value has been computed for Kimi-K2.5 or Sonnet-4.5 before the seal.
