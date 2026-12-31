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
| `requirements.txt`, `requirements.lock` | The packages of the study (frozen), and the same list with everything they need and the SHA-256 of each |
| `Dockerfile` | The same set-up on every computer. Runs all offline checks with one command |
| `DECISIONS.md`, `DEVIATIONS.md`, `ISSUES.md` | The author's 30 decisions, every change to the plan, known issues |
| `tools/` | `check_all.sh` runs every offline check, `update_repro.py` keeps the fingerprint list up to date, `check_report.py` traces every number of a report, `restore_cache.py` turns archived replies back into an answer store |
| `fullrun/` | How the confirmatory run is collected on free machines (`.github/workflows/fullrun.yml` for the API models, `.github/workflows/fullrun-local.yml` for the local models, at most 6 at a time), and its deviation notes R1 and R2. `final_run.py` is the one final run (`.github/workflows/final-run.yml`), `second_look.py` calculates its main numbers a second time, and `registered_extras.py` adds the registered analyses that the frozen code lacks |
| `site/` | The [live page](https://keyur140.github.io/logic-x-ai/) (`.github/workflows/pages.yml` publishes it) |
| `wiki/` | The source of these wiki pages, published to the GitHub wiki automatically (`.github/workflows/wiki-sync.yml`) |
| `.github/README.md` | The front page on GitHub. The full `README.md` is frozen together with the study |
| `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md` | How to help, how to treat each other, how to report a security problem |
| `CITATION.cff`, `.zenodo.json`, `LICENSE`, `COMMERCIAL.md`, `COPYRIGHT.md`, `NOTICE.md` | Citation, archiving and licence |
