# Files guide (OSF supplement)

| Folder | What is inside |
|---|---|
| `01_preregistration/` | The frozen preregistration, `FREEZE.json` (SHA-256 of every study file) and `OSF_REGISTRATION.md` |
| `02_code/` | The complete GitHub repository, unzipped (code, configs, prompts, tests, docs, synthetic example outputs, preprint source) |
| `03_reports/` | Re-pilot report, exploratory report on synthetic data, project brief, impact guide, protocol preprint PDF |
| `04_pilot_runs/` | v0.1 pilot on Groq (development items only): data, analysis, figures, report, hashes |
| `05_repilot_runs/` | v0.2.1 re-pilot of the 4 difficulty levels and the G5 manipulation checks (development items only) |
| `06_package/` | `logic-x-ai-study-v0.2.1.zip` (the download-and-run package) and its `.sha256` |
| `07_raw_model_replies/` | Every raw model reply from the pilots, one JSON per line, keyed by request SHA-256. Lets anyone re-score without new API calls |
| `SHA256SUMS.txt` | SHA-256 of every file above |

**Pilot and re-pilot data are development data.** They used a separate seed and are never part of the confirmatory analysis. Confirmatory data will be deposited separately, with its own DOI, after the full run.

## Checking the files
Download everything, then in that folder run:
```bash
sha256sum -c SHA256SUMS.txt
```
Every line should say `OK`. The registration itself (https://osf.io/6h89j/) holds its own archived copy of the preregistration, freeze file and package with the same hashes.

# Files guide (GitHub repository)

| Folder or file | What is inside |
|---|---|
| `src/logicxai/` | The study code (frozen): puzzles, prompts, scoring, gates, analysis, reports |
| `configs/study.yaml` | Every setting and model (frozen) |
| `preregistration/`, `docs/` | Preregistration text and documents (frozen) |
| `freeze/` | `FREEZE.json` (SHA-256 of every study file) and the registered v0.2.1 freeze |
| `REPRODUCE.md` | Exact commands, models, dataset revisions, seeds and package pins, kept up to date automatically |
| `SHA256SUMS.txt` | SHA-256 of every file in the repository (checked on every change) |
| `fullrun/` | How the confirmatory run is collected on free machines (`.github/workflows/fullrun.yml` for the API models, `.github/workflows/fullrun-local.yml` for the local models, at most 6 at a time), and its deviation note R1 |
| `wiki/` | The source of these wiki pages, published to the GitHub wiki automatically (`.github/workflows/wiki-sync.yml`) |
| `CITATION.cff`, `.zenodo.json`, `LICENSE`, `COMMERCIAL.md`, `COPYRIGHT.md`, `NOTICE.md` | Citation, archiving and licence |
