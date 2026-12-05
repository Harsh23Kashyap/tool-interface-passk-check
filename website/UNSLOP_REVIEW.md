# Unslop review

Audit list: Unslop signs (Damir Sokolovsky, CC BY 4.0, commit 620163e), every group checked against 3 screenshots from the QA run: desktop-home.png, tablet-text-200.png and phone-text-250.png.

## Signs found and fixed
- Components, repeated labels: every strip row repeated "BashOnly" and the setup name beside its cells, under column headings that already say it. Fixed: the tags are now visually hidden and kept as accessible names for screen readers.
- Type, headline at 250% text: the h1 word "consistently" ran 10px past a 390px phone. Fixed: smaller clamp floor for the h1.

## Signs checked and absent
- Surfaces and color: no gradients, glows, glass or blobs. One accent (#a9510d light, #e8935a dark), used on the right-column rule, the zero line, links and the selected pair in the chart.
- Type: headings at weight 500, sentence case, no tracked uppercase labels, tabular mono figures, no italic emphasis.
- Icons: none used; no emoji.
- Spacing: 4px steps; sections split by one hairline.
- Copy: no greetings, exclamation marks or hype words; every result has its denominator.
- Components: no pills or badges; one chart with one highlight colour; no stat cards.
- Landing: asymmetric split first screen, one action (open the saved pair in the bench).
- Motion: only the user-started step-through, hidden under reduced motion.

## Left as is
- On the tablet at 200% text the chart scales down inside its scroll region, so its labels get small. Its values are repeated in the chart description for screen readers and in the bench readout.
- The phone screenshot at 250% text is very tall (20,102 px) and was too small to read when opened, so line-level reading at that size rests on the QA checks (no overflow, no squeezed column), which pass.

QA: the first full run failed 2 of 39 checks (phone 250% overflow, desktop layout shift 0.056); after the fixes and the review fix above it passes 39 of 39. Earlier reports are in qa/history/.
