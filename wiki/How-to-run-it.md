# How to run it

The complete, always-current guide (exact model IDs, dataset revisions, seeds and hashes) is [`REPRODUCE.md`](https://github.com/keyur140/logic-x-ai/blob/main/REPRODUCE.md).

You need Python 3.11+ and, for the small local models, [Ollama](https://ollama.com/download). Everything uses free tiers: cost USD 0.

```bash
# 1. Download the latest release zip, check it, unzip
sha256sum logic-x-ai-study-v0.2.1.zip      # must match the SHA-256 in the release notes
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
