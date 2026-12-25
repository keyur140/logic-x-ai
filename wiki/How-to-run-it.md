# How to run it

*Only want to check the study? [Check it yourself](Check-it-yourself) is shorter.*

The complete, always-current guide (exact model IDs, dataset revisions, seeds and hashes) is [`REPRODUCE.md`](https://github.com/keyur140/logic-x-ai/blob/main/REPRODUCE.md).

You need Python 3.12+ (the pinned packages need it) and, for the small local models, [Ollama](https://ollama.com/download). Everything uses free tiers: cost USD 0.

```bash
# 1. Get the exact files and check every one
git clone https://github.com/keyur140/logic-x-ai && cd logic-x-ai
git checkout v0.3.0                         # code archived on Zenodo: 10.5281/zenodo.25074008
sha256sum -c SHA256SUMS.txt                 # every file must say OK
pip install -r requirements.txt && pip install -e .
cp .env.example .env                        # paste your free keys (Groq, Google AI Studio, Mistral)

# 2. Optional: download the local open models (about 100 GB)
python scripts/setup_ollama.py

# 3. Tests, offline test, model check, time estimate, pilot
./run.sh            # macOS / Linux
run.bat             # Windows

# 4. The full registered study (refuses to run unless MATCHES_FREEZE)
./run.sh full
```

Useful single commands:

```bash
python -m logicxai status                   # MATCHES_FREEZE, or the files that changed
python -m logicxai plan                     # calls, tokens and days under free daily limits
python -m logicxai run --profile mock_quick # 1-minute offline smoke test
python -m logicxai verify runs/<run id>     # check every output file against its SHA-256
```

Free API tiers have daily limits. When every key for a model is used up, the run prints `PAUSED` and continues later from the cache; nothing is asked twice and results are identical.

## What every run saves (`runs/<run id>/`)
`manifest.json` (author, seeds, versions, models, hashes, gates, self-checks) · `config/` · `items/` · `assistant/` · `raw/trials.jsonl` · `scored/` · `analysis/results.json` + figures · `reports/report.pdf`, `report.html`, `data_card.md` · `logs/` · `SHA256SUMS.txt`.

## How the registered run is being done right now
The confirmatory run (from 15 Dec 2026) collects answers on free GitHub runners, a free Kaggle GPU and the free APIs, then runs the frozen pipeline once over all saved answers. See [Confirmatory run (live)](Confirmatory-run) and `REPRODUCE.md` step 5.
