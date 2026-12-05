# Environment setup on a fresh machine

1. Install uv (0.11.31 used here) and let it fetch CPython 3.12.
2. `cd environment && uv sync` builds `.venv` from `uv.lock` (pytest 8.4.2 and its 5 dependencies).
3. Download the data archive (about 749 MB) into the shared cache and check it:

```
mkdir -p ../../../cache/datasets/tool-arch-study && cd ../../../cache/datasets/tool-arch-study
curl -L -o tool-arch-study-data.zip "https://drive.usercontent.google.com/download?id=19CFyQoD_gv_VQbn5zjj9y1hi1_I7dxQb&export=download&confirm=t"
shasum -a 256 tool-arch-study-data.zip   # expect 59b0e867bf36c41f330d5eba23d3b91ac5a4fe867aef695ce2502136add5d4b4
unzip -q tool-arch-study-data.zip "data/processed/table2/*" "data/processed/table4/*"
```

4. `src/passk.py` reads the data from the absolute cache path in `DATA_ROOT`; edit that one line on another machine.
5. Tests: `environment/.venv/bin/pytest -q -p no:cacheprovider tests` from the package root.
