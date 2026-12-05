# Data and licenses

| Item | Source | License | How it is used here |
| --- | --- | --- | --- |
| Paper, arXiv 2608.11386v1 | https://arxiv.org/abs/2608.11386 | arXiv distribution license | Read; numbers cited with table references. Not redistributed. |
| Code, tool-arch-study at fd3fbbe | https://github.com/XZ-X/tool-arch-study | No top-level license | Two scripts read to learn the code path; kept out of public files. Eq. 2 reimplemented in `src/passk.py`. |
| Agent source in the same repository | `agent_src/trae-agent`, `agent_src/simple-agent` | MIT (Copyright 2025 ByteDance Ltd.) | Not used. |
| Data, tool-arch-study-data.zip | https://drive.google.com/file/d/19CFyQoD_gv_VQbn5zjj9y1hi1_I7dxQb/view (748,538,616 bytes, sha256 59b0e867bf36c41f330d5eba23d3b91ac5a4fe867aef695ce2502136add5d4b4) | None stated | Not shipped. Only `data/processed/table2` and `table4` were extracted locally. |
| Our code and text | this package | MIT (`LICENSE`) | All files we wrote. |

## Open decision before publishing
`website/dist/data.json` and `website/public/data.json` carry per-instance pass and fail counts projected from the released outcome file, which states no license. The `results/` files also hold per-instance values derived from it. Before a public release, Harsh decides one of: keep them with attribution, or rebuild the site and results to ship only pair-level deltas and intervals. Until that decision this package is not cleared for public release.
