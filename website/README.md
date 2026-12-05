# website

Static site for this study (Vite and TypeScript). `npm ci`, then `npm run build` (runs `build/project_data.py`, which needs the cached outcome file, then writes `dist/`), `npm run check` (compares every field of `dist/data.json` with the results and `claims.json`), `npm run preview` (127.0.0.1 only). Set `SITE_BASE` to the host path before building. `tools/check_export.py <export.json> dist/data.json` checks a bench export. Design notes: `UI-SPEC.md`, `UNSLOP_REVIEW.md`.
