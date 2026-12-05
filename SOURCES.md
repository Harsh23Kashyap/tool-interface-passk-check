# Sources

| Source | URL | Version or commit | License | Used for |
| --- | --- | --- | --- | --- |
| Paper: The Devil Is in the Interface (Xu et al., COLM 2026) | https://arxiv.org/abs/2608.11386 | arXiv v1, PDF sha256 5fece40cae126d45328187f4831e9d12da71e96fbe4e628e535328bd3b5f6de1 | arXiv distribution license | Method, metric definition (Appendix A, Eq. 2), Table 2 and Table 4 values |
| Code: tool-arch-study | https://github.com/XZ-X/tool-arch-study | fd3fbbe111f19afe156942338db2f79dfec4185d | None at top level (no LICENSE file); kept in private/ only | Read `scripts/reproduce_from_processed.py` (40 lines) and `scripts/reproduce_table2.py` (106 lines) to learn the Table 2 code path |
| Agent source inside the same repository | https://github.com/XZ-X/tool-arch-study/tree/fd3fbbe111f19afe156942338db2f79dfec4185d/agent_src | same commit | MIT (Copyright 2025 ByteDance Ltd.) in `agent_src/trae-agent/LICENSE` and `agent_src/simple-agent/LICENSE` | Not used; license recorded only |
| Data: tool-arch-study-data.zip | https://drive.google.com/file/d/19CFyQoD_gv_VQbn5zjj9y1hi1_I7dxQb/view | 748,538,616 bytes; README sha256 59b0e867bf36c41f330d5eba23d3b91ac5a4fe867aef695ce2502136add5d4b4 | None stated | Planned input for the Table 2 recomputation (not downloaded yet) |
| Benchmark behind the data: SWE-bench Live (Zhang et al., 2025) | cited in the paper, Section 2.2 | not fetched | not checked | Context only |
| Candidate not chosen: Synthesizing Performance Constraints for Evaluating and Improving Code Efficiency (NeurIPS 2025) | https://arxiv.org/abs/2505.23471 ; https://github.com/UChiSeclab/perfforge | README and LICENSE read from the main branch on 2026-12-02 | Apache-2.0 | Feasibility gate only |
