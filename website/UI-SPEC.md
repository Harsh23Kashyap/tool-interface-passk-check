# UI spec: tool interfaces and coding-agent consistency

## Audience and job
A reader who knows coding agents and benchmarks (the professor, a lab member) and has two minutes. Job: see the paper's question, what it reported, what this study re-scored from the released outcomes, and then check one real comparison themselves: pick a model and a tool setup, see which of the 65 instances flip between setups, and export that comparison as a file a bundled checker recomputes.

## Research object and visual direction
The object is a grid of agent runs: 65 instances, each run 10 times under each tool setup, each run a pass or a fail from hidden tests. pass^k is a count over those cells. The page looks like a run sheet from a test lab: warm off-white paper, dark ink, hairline rules, figures in a monospace face, and one burnt-orange accent used for the selected pair and the zero line only.
- Product: a re-scoring of one paper's released agent outcomes, with a bench for checking one comparison.
- Character: exact, plain, a little warm.
- World: a printed run sheet on a lab bench, pencil ticks in boxes.
- Signature: rollout strips. For one instance, 10 cells for BashOnly beside 10 cells for the chosen setup; a filled cell is a passing run. Only instances where the two setups disagree at the chosen k are listed by default.

## Type pairing
Futura for headings and labels (fallback Avenir Next, Trebuchet MS, sans-serif), weight 500, sentence case. Charter for running text (fallback Iowan Old Style, Georgia, serif). Menlo for figures and instance ids (fallback ui-monospace, monospace), tabular figures.

## Palette with contrast
Light: background #f7f4ee, ink #1d1b18 (15.65:1), muted #5b554c (6.72:1), accent #a9510d (4.94:1 on the background, used as text and lines), hairline #8f8676 for UI lines (3.28:1), pass cell #1d1b18.
Dark: background #17150f, ink #ede8de (14.95:1), muted #b3aa9b (7.94:1), accent #e8935a (7.61:1), hairline #7d7466 (3.96:1).
All pairs are listed in palette.json and checked by `prt contrast`.

## Spacing
4px base; steps 4, 8, 12, 16, 24, 32, 48. Text column at most 68ch. Cards are not used; sections are separated by a hairline and 48px.

## Layout archetype
Run sheet split. First screen: left column holds the question and what the paper did and reported; right column holds our re-scoring result with its denominator, the control beside it, one saved example (Kimi-K2.5 NLSearch against BashOnly) and one action (open the bench). Below: the measured chart, the bench, then disclosures for the paper method, the reproduction, the extension, limits, evidence and sources. Columns stack below 56rem.

## Measured chart
One interval chart: the 15 pass^5 deltas against BashOnly (10 primary pairs for Kimi-K2.5 and Sonnet-4.5, 5 control pairs for Qwen3Coder-30B), each a point with its 95 percent bootstrap interval, a zero line and a shaded band for the 0.03 tie margin. The pair open in the bench carries the accent. Values come from data.json, projected from results/extension/intervals.json, which claims C1 to C6 cite.

## Control states
Selects and buttons are 44px high, 1px hairline border, 3px focus ring in the ink colour. Pressed buttons use aria-pressed and a filled ink background. Disabled export is not used: export always reflects the current selection.

## Motion
One playback: "Step through" walks the discordant instances of the open pair, one per 900 ms, and stops at the last one. User started, pausable, pauses when the tab is hidden, and the button is hidden under reduced motion (the full list is already shown). No other animation.

## Copy tone
Plain statements with denominators. No exclamation marks, no hype words. Headings name the setting a claim belongs to (model, k, sample).

## Data rule
Static text numbers come from claims.json display values or the allow list (arXiv id, year). The bench shows per-pair values from data.json, which build/project_data.py writes from validated results and build/check_projection.py compares back field by field. Per-instance pass and fail cells are a projection of the authors' released outcome file (no license stated); DATA_AND_LICENSES.md must settle whether that projection can be published.

## References used
- Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): signs list used for the audit; decision: one accent, quiet chrome, sentence-case labels, one rich element (the strips).
- Forest plots in clinical trial reports: decision: deltas as points with intervals on one shared axis with a zero line.
- Printed test-run sheets with tick boxes: decision: the 10-cell strip as the signature and the warm paper ground.
- The paper's own Table 2 layout (setups by models by k): decision: the bench selects in the same three dimensions and uses the paper's setup names.
