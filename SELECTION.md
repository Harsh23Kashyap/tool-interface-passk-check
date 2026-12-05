# Paper selection

Checked 2026-12-02. Quick depth: two candidates, first that passes the gate wins.

Gate: CPU-only Apple laptop, free tools, pip or npm code, public data, primary experiment plus its clean rerun under about 30 minutes, no compile-from-source toolchain, no wall-clock timing study, no live-target exploit work.

Substance scores: scientific value /30, centrality to the professor /25, headroom /20, scale invariance /15, application and fit /10.

## Candidate 1: Synthesizing Performance Constraints for Evaluating and Improving Code Efficiency

- Venue and year: NeurIPS 2025. arXiv 2505.23471. OpenReview https://openreview.net/forum?id=Qh458ZamHm
- Authors: Jun Yang, Cheng-Chi Wang, Bogdan Alexandru Stoica, Kexin Pei (4th of 4, last author). Kexin Pei's affiliation: The University of Chicago (the repository is under the UChiSeclab GitHub organization).
- Open-access URL: https://arxiv.org/abs/2505.23471
- Code and data: https://github.com/UChiSeclab/perfforge, LICENSE file read: Apache License 2.0. Generator code is a separate repository (https://github.com/UChiSeclab/wedge), not checked further because the gate already failed.
- Feasibility gate: FAIL.
  - Data scale: the README states the main branch is "about 51 GiB" for 207 problems. That is over the 3 GB package limit and the shared cache cap.
  - Measurement: the result is how much the synthesized inputs slow down AlphaCode C/C++ solutions (the released `mapping.json` records "measured mean runtime"). Reproducing it means compiling C/C++ solutions and timing them, which is a wall-clock timing study.
- Substance scores (recorded, not used): value 24, centrality 22, headroom 14, scale invariance 6, fit 9 = 75/100.

## Candidate 2: The Devil Is in the Interface: Evaluating How Tool Architecture Shapes Coding Agent Behavior

- Venue and year: COLM 2026 (the PDF header says "Published as a conference paper at COLM 2026"). arXiv 2608.11386v1, 11 Aug 2026.
- Authors: Xiangzhe Xu (Purdue), Hamidreza Saghir, Qianhui Wu, Marc-Alexandre Côté, Tong Wang, Kiran Lakkaraju (Microsoft Research), Kexin Pei (7th of 8, The University of Chicago), Xiangyu Zhang (Purdue).
- Open-access URL: https://arxiv.org/abs/2608.11386
- Code: https://github.com/XZ-X/tool-arch-study at commit fd3fbbe111f19afe156942338db2f79dfec4185d. No top-level LICENSE file (LICENSE, LICENSE.md and LICENSE.txt all return 404). The `agent_src/trae-agent/` and `agent_src/simple-agent/` folders carry a ByteDance MIT license; the reproduction scripts in `scripts/` have no license. Consequence: upstream scripts stay in `private/`; public code reimplements the pass^k formula (Appendix A, Eq. 2).
- Data: one Google Drive archive `tool-arch-study-data.zip`, 748,538,616 bytes, sha256 stated in the README as 59b0e867bf36c41f330d5eba23d3b91ac5a4fe867aef695ce2502136add5d4b4. No data license is stated. It downloads without login. It goes under the shared cache, not the package.
- Primary experiment to reproduce: Table 2 (pass^5, pass^7, pass^9 for 6 tool architectures by 3 actors, 65 SWE-bench Live instances by 10 rollouts), plus Table 4 (10 and 30 repeats, BashOnly vs Atomic). This re-scores released agent outcomes; no model runs.
- Feasibility gate: PASS.
  - Compute: `reproduce_table2.py` (106 lines, read in full) reads `data/processed/table2/inputs.json` and computes C(passes, k) / C(repeats, k) per task with the Python standard library. Estimated seconds of CPU per run; the download (about 749 MB) is the slow part.
  - Tools: Python 3 standard library; the only listed requirement is `reportlab>=3.6,<5` (pip), used for figure PDFs.
  - Data: public, no login.
  - Scale: the full released outcome set is small enough to use in full, so no down-scaling is needed.
  - Not a timing study, no compile step, no live targets.
- Substance scores: value 22, centrality 10 (7th of 8 authors, a Purdue and Microsoft Research led study), headroom 15 (pass^k assumes i.i.d. rollouts and the Kimi-K2.5 gains are 0.013 to 0.014, so the uncertainty around small deltas is open to test from released outcomes), scale invariance 13, fit 8 = 68/100.

## Chosen paper

Chosen paper: The Devil Is in the Interface: Evaluating How Tool Architecture Shapes Coding Agent Behavior (arXiv 2608.11386v1).

Why: it is the first of the two candidates that passes the gate. Candidate 1 scores higher on substance and centrality but fails on data size (about 51 GiB) and on being a runtime measurement study. Candidate 2's main consistency result can be recomputed from released outcomes on a CPU in minutes. Its weakness for this package is centrality: Kexin Pei is a middle author, so the study should say that plainly and not present the work as his lab's.
