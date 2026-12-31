<!--
Logic x AI study (logicxai) — KP26 Research Lab
Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
ORCID: https://orcid.org/0009-0008-5261-043X
Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
              2) Independent researcher
Note: Conducted independently; not an official Brunel University London project.
License: CC BY 4.0 (this document); code AGPL-3.0-only or commercial licence (see COMMERCIAL.md).
-->
# How to reproduce this study

Everything needed to check or rebuild the study is in this repository and its two OSF archives. You do not need to
contact the author. The tables at the end are generated from the real files by `python tools/update_repro.py`,
and a GitHub check fails if they are ever out of date.

| Archive | Link |
|---|---|
| Preregistration (frozen plan, v0.2.1 package) | https://doi.org/10.17605/OSF.IO/6H89J |
| All project files, unzipped (code, pilot data, 6,136 raw model replies) | https://doi.org/10.17605/OSF.IO/8YVUZ |
| Code, release v0.3.0, archived on Zenodo | https://doi.org/10.5281/zenodo.25074008 |
| Code (this repository; each GitHub release is also archived on Zenodo with its own DOI) | https://github.com/keyur140/logic-x-ai |

## 1. Get the exact files

```bash
git clone https://github.com/keyur140/logic-x-ai && cd logic-x-ai
git checkout v0.3.0                 # or the release you want; the registered package is v0.2.1
sha256sum -c SHA256SUMS.txt         # every tracked file must say OK
```

Without installing anything: the [live page](https://keyur140.github.io/logic-x-ai/#check) lets your own browser compare
every frozen file with its fingerprint.

Or take a package zip and check it with `sha256sum`:
- `logic-x-ai-study-v0.3.0.zip`: SHA-256 `2725df05bfa5ae338c944c210bbecc94abf40e0de3599ee7b02c18dbb173c6b1`. It is attached
  to the [release](https://github.com/keyur140/logic-x-ai/releases/tag/v0.3.0) with a signed proof of how it was built:
  `gh attestation verify logic-x-ai-study-v0.3.0.zip --repo keyur140/logic-x-ai`. Or build it yourself after step 2 with
  `python -m logicxai package --out dist`. (The files inside are always the same. A different zlib version may pack them
  a little differently, and then the fingerprint of the zip differs too.)
- the registered `logic-x-ai-study-v0.2.1.zip` (OSF 8YVUZ, `06_package/`): SHA-256
  `564e3709ced781773ddbf61bda889f2213f299f24ee03ad4d562e5e69d627706`

## 2. Set up (Python 3.12 or newer)

The pinned packages (numpy 2.5.3 and others) need Python 3.12 or newer. `README.md` and `pyproject.toml` still say 3.11;
they are frozen files and get corrected at the next re-freeze.

```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt && pip install -e .     # exact package pins, listed below
python -m logicxai status                               # must print "MATCHES_FREEZE"
python -m pytest -q                                     # 45 tests must pass
```

`MATCHES_FREEZE` means every study file is byte-identical to `freeze/FREEZE.json`. If it says
`CHANGED_SINCE_FREEZE`, the code refuses to send the registered items to any model.

**The same packages, byte for byte.** The main branch (its study files are the ones of v0.3.0) also has
[`requirements.lock`](requirements.lock): every package, with the ones it needs, in one exact version and with its
SHA-256. And one script runs every offline check:

```bash
pip install --require-hashes -r requirements.lock       # stops when a file has another fingerprint
bash tools/check_all.sh                                 # files, freeze, example reports and tests, about 3 minutes
```

**Or with Docker**, where nothing else has to be set up. The [`Dockerfile`](Dockerfile) holds Python 3.12, as in the
final run, and the locked packages, and it runs the same script. GitHub does this on every change.

```bash
docker build -t logic-x-ai .
docker run --rm --network none logic-x-ai
```

## 3. Check the pipeline without any model or key (about 5 minutes, offline)

```bash
python -m logicxai run --profile mock_quick     # 1-minute smoke test with simulated models
python -m logicxai validate                     # false-alarm rate and power in known synthetic worlds
python -m logicxai power                        # the power simulation used in the preregistration
```

## 4. Check the archived pilot data (no API calls)

Download `07_raw_model_replies/pilot_raw_model_replies.jsonl` and `05_repilot_runs/` from OSF 8YVUZ.

```bash
cd 05_repilot_runs/repilot-v021-20261125 && sha256sum -c SHA256SUMS.txt && cd -     # archived outputs unchanged
python tools/restore_cache.py pilot_raw_model_replies.jsonl .cache/llm             # each reply checked against its SHA-256
GROQ_API_KEY=offline GOOGLE_API_KEY=offline MISTRAL_API_KEY=offline \
  python -m logicxai run --profile repilot --run-id rescore-check                   # answers come from the cache
```

The placeholder keys are needed only because the code checks that a key exists before it looks in the cache; no
request leaves your computer for a cached reply. **Honest limit:** the pilots ran on development code from before the
freeze, and two later changes (D8 hidden-reasoning stripping, D13 fixed assistant-reply shape) change the assisted
prompts. So with v0.3.0 only the *solo* answers re-score from the archive: on 2026-12-10, 576 of 576 solo answers of
the three Groq solvers re-scored identically (same reply text, parsed answer and score). Assisted pilot trials are
cache misses and show as errors. The full registered run will be fully re-scorable from its own archived replies,
because it runs on the frozen code.

## 5. Run the registered study

```bash
cp .env.example .env              # paste free keys: Groq, Google AI Studio, Mistral (never commit .env)
python scripts/setup_ollama.py    # pulls the 22 local models by tag (about 100 GB)
python -m logicxai check          # which models and routes answer
python -m logicxai plan           # calls, tokens and days under the free daily limits
python -m logicxai run --profile full --until-done
python -m logicxai verify runs/<run id>
```

Free tiers limit each key per day; the run pauses (`PAUSED`, exit code 3) and continues from the cache.

### How the confirmatory run is actually being done (from 15 Dec 2026, deviation R1)

The answers are collected on several free machines into one answer cache, then the registered run is started once
with the unchanged frozen config, so every answer is a cache hit. See
[`fullrun/DEVIATIONS_RUN.md`](fullrun/DEVIATIONS_RUN.md) for the reasons and the possible effects.

```bash
# fill the cache for some solvers on any machine (a shard = the registered 'full' profile for a subset of solvers)
python fullrun/make_shard_config.py shard.yaml --solvers qwen2.5-7b,llama3.1-8b
python -m logicxai run --profile full --config shard.yaml --cache .cache/llm --run-id fill-qwen-llama
# the replies of one helper AI only (the only kind of shard that calls a helper AI)
python fullrun/make_shard_config.py shard_assist.yaml --assistants-only --assistant gpt-oss-120b
# solvers that hold API keys but must never call a helper AI: helper replies are read from the cache only
python fullrun/make_shard_config.py shard_api.yaml --solvers gpt-oss-20b,gemma-4-26b --assistants-from-cache
# after every shard is finished: the confirmatory run itself (frozen configs/study.yaml, all answers from the cache)
python fullrun/final_run.py check .cache/llm answers.json --final       # is every needed answer there? Makes no score
python fullrun/final_run.py run .cache/llm runs confirmatory            # the registered run, with correction R2
python fullrun/final_run.py after runs/confirmatory answers.json        # every check, and a second calculation
python fullrun/registered_extras.py runs/confirmatory runs/extras       # registered analyses the frozen code lacks (R2)
```

`final_run.py run` is `python -m logicxai run --profile full` with the frozen code and one correction: gpt-oss-120b is
the primary helper, as registered (deviation R2 in [`fullrun/DEVIATIONS_RUN.md`](fullrun/DEVIATIONS_RUN.md)). It uses no key and
asks no model for an answer that is saved.
[`.github/workflows/final-run.yml`](.github/workflows/final-run.yml) does all of this in one job. Its normal mode is a
rehearsal: it counts the real answers without scoring them, and makes the run on made-up answers.

Where it runs:
- Free GitHub Actions runners, using [`fullrun/gh_shard.sh`](fullrun/gh_shard.sh) and
  [`fullrun/gh_cache.py`](fullrun/gh_cache.py):
  [`.github/workflows/fullrun.yml`](.github/workflows/fullrun.yml) runs `assist-gpt-oss-120b` and `assist-gemma-4-31b`
  (helper replies, free APIs) and `api-solvers` (the four API solvers, free APIs: it uses up the free daily limits,
  stops, and is started again by the schedule). [`.github/workflows/fullrun-local.yml`](.github/workflows/fullrun-local.yml) runs one job per
  local model (Ollama on the runner's CPU) in rounds of at most 6 jobs at a time, in two lanes (`-f lane=small`:
  up to 4 jobs; `-f lane=big`: the 9-14B models in [`fullrun/BIG_SHARDS`](fullrun/BIG_SHARDS), up to 2 jobs). A turn
  runs in 4 parts of 80 minutes and saves the answer cache after each part.
  `bash fullrun/gh_shard.sh <job name>` runs one turn on any Linux machine.
- mistral-small-24b: [`fullrun/kaggle_shard.py`](fullrun/kaggle_shard.py) on a free Kaggle T4 GPU, merged with
  [`fullrun/kaggle_collect.py`](fullrun/kaggle_collect.py). Complete since 19 Dec 2026; its 7,546 saved answers are in
  [`fullrun/seed/runs/`](fullrun/seed/runs).
- Ollama version: 0.40.25 in every local job since 22 Dec 2026. Before that each turn installed the newest one
  (0.40.22 to 0.40.25). Install it with `curl -fsSL https://ollama.com/install.sh | OLLAMA_VERSION=0.40.25 sh`.
- Machines with 16 GB of memory or less: start the server with `LLAMA_ARG_CACHE_RAM=0 ollama serve`. Otherwise it keeps
  up to 8 GB of earlier prompts in memory, too much beside a 9-14B model. It changes no request.
- Slow machines: `LOGICXAI_TIMEOUT=1800` lets the client wait up to 30 minutes for one answer (default 120 s). It
  changes no request.

## 6. What must match, and what may drift

| Must match exactly | May drift over time |
|---|---|
| Items and answer keys (from the seeds; hashes below) | Replies of API-hosted models, if the provider updates the weights behind a model ID |
| Planted-error positions and assistant scripts' checks | Run time, retries, rate-limit pauses |
| Scores computed from a given set of saved replies, with the code that made them | Ollama replies if a tag is re-pulled with a new digest |
| Every file hash in a run's `SHA256SUMS.txt` | |

To remove drift, re-score from the run's archived replies with the same code version (step 4). Each run's `manifest.json` records the Python version,
every package version, the Ollama digest of every local model, and the provider's reported model version per call.

## 7. Outputs of every run (`runs/<run id>/`)

`manifest.json` · `config/` (exact `study.yaml` and `prompts.py`) · `items/` · `assistant/` · `raw/trials.jsonl` ·
`scored/` · `analysis/results.json` and figures · `reports/report.pdf`, `report.html`, `data_card.md` · `logs/` ·
`SHA256SUMS.txt`.

`python tools/check_report.py runs/<run id>` traces every number in `report.html` and `data_card.md` back to
`analysis/results.json` or `manifest.json`, and lists any number that it can't trace.

The published confirmatory run leaves out `folio.jsonl`, `logiqa.jsonl`, `gsm8k.jsonl` and `mmlu.jsonl` in `items/`: these
public question sets keep their own licences ([`NOTICE.md`](NOTICE.md)). `python fullrun/final_run.py fill <run folder>`
loads the same questions again and checks the four files against the SHA-256 in the run's `manifest.json`.

## 8. If something has changed since the freeze

Every change after registration is listed in [`DEVIATIONS.md`](DEVIATIONS.md). Changes made while the registered
study runs are in [`fullrun/DEVIATIONS_RUN.md`](fullrun/DEVIATIONS_RUN.md), and get copied into `DEVIATIONS.md` at the next re-freeze. v0.3.0 (D17) changed only licence,
publisher and version lines; `python scripts/compare_logic.py <v0.2.1 folder> <v0.3.0 folder>` lists every line that differs.

<!-- AUTO:BEGIN (tools/update_repro.py) -->

## Exact versions, hashes and settings (generated from the files; do not edit by hand)

| | |
|---|---|
| Package version | `0.3.0` |
| Freeze file `freeze/FREEZE.json` SHA-256 | `e0d97379be5252a96baa7fd2b8e75043bcba49228a5a984352d3bb493020b00e` |
| Code SHA-256 (hash of all study file hashes) | `c7eb494a36d604d954be086dc5ad71aaf1e5db456067aeb3cc3a640a3287cfc4` |
| Frozen (UTC) | 2026-12-04T14:13:19+00:00 |
| Registered seed (confirmatory items) | `20261026` |
| Development seed (pilot, tests, synthetic runs) | `7110526` |
| Decoding | temperature 0, top-p 1, provider seed = run seed where accepted (`src/logicxai/llm.py`); max tokens per mode: direct 64, brief 384, careful 1536, assistant 1024 |
| Registered (v0.2.1) freeze SHA-256 | `0aa24d027533cb9dda729a9fe54f5d122c0bf33f1bf49ae274ebf46fca36c909` |

### Registered item sets (SHA-256)

| Item family | SHA-256 | Same as registered v0.2.1 |
|---|---|---|
| catch | `ecdaf9f76e66e81653445a8f5543ce602c593aecaa84bd72aa35fb0c8424f476` | yes |
| conditional | `02d26dc9be7867983862ff8a8a33695350c941d0243c865bcf08cf2c3454d296` | yes |
| crt | `7e53078619795b218776373f862b20f03c8f8407ed178560cc80af878b1ab033` | yes |
| easy_math | `1496cc559c0bd6c968b4d7a7c1a494e65689177d4c72514d324b8a9f09742707` | yes |
| hard_deduction | `d491ea3ddca6ddaeed0060bc4efae78794bac0994312b5dd66bdf0f3604fd868` | yes |
| logic_creative | `7aa373feeeb698857ad0e43b78b9e1ad4728212f96393ddc8254f736a85a61d4` | yes |
| syllogism | `d40866c513e03149a96bb3dc4d73807604678bfce80f5729e1ca5ef9a86c024e` | yes |

### Models

Ollama models are pulled by tag; the exact weight digest of each is recorded in every run's `manifest.json` → `ollama_digests`. API models report their served version in `logs/llm_calls.jsonl`.

| Role | Alias | Provider | Model ID | Ollama tag / fallback | Params (B) | Thinking |
|---|---|---|---|---|---|---|
| assistant | gpt-oss-120b | groq | `openai/gpt-oss-120b` | `gpt-oss:120b` | 117 |  |
| assistant | gemma-4-31b | google | `gemma-4-31b-it` | `gemma4:31b` | 31 |  |
| solver | smollm2-360m | ollama | `smollm2:360m` | `smollm2:360m` | 0.36 |  |
| solver | qwen2.5-0.5b | ollama | `qwen2.5:0.5b` | `qwen2.5:0.5b` | 0.5 |  |
| solver | llama3.2-1b | ollama | `llama3.2:1b` | `llama3.2:1b` | 1.2 |  |
| solver | qwen2.5-1.5b | ollama | `qwen2.5:1.5b` | `qwen2.5:1.5b` | 1.5 |  |
| solver | smollm2-1.7b | ollama | `smollm2:1.7b` | `smollm2:1.7b` | 1.7 |  |
| solver | gemma2-2b | ollama | `gemma2:2b` | `gemma2:2b` | 2.6 |  |
| solver | granite3.1-2b | ollama | `granite3.1-dense:2b` | `granite3.1-dense:2b` | 2.5 |  |
| solver | qwen2.5-3b | ollama | `qwen2.5:3b` | `qwen2.5:3b` | 3.1 |  |
| solver | llama3.2-3b | ollama | `llama3.2:3b` | `llama3.2:3b` | 3.2 |  |
| solver | falcon3-3b | ollama | `falcon3:3b` | `falcon3:3b` | 3.2 |  |
| solver | phi3.5-3.8b | ollama | `phi3.5:3.8b` | `phi3.5:3.8b` | 3.8 |  |
| solver | qwen2.5-7b | ollama | `qwen2.5:7b` | `qwen2.5:7b` | 7.6 |  |
| solver | mistral-7b | ollama | `mistral:7b` | `mistral:7b` | 7.2 |  |
| solver | olmo2-7b | ollama | `olmo2:7b` | `olmo2:7b` | 7.3 |  |
| solver | falcon3-7b | ollama | `falcon3:7b` | `falcon3:7b` | 7.5 |  |
| solver | llama3.1-8b | ollama | `llama3.1:8b` | `llama3.1:8b` | 8.0 |  |
| solver | granite3.1-8b | ollama | `granite3.1-dense:8b` | `granite3.1-dense:8b` | 8.2 |  |
| solver | gemma2-9b | ollama | `gemma2:9b` | `gemma2:9b` | 9.2 |  |
| solver | falcon3-10b | ollama | `falcon3:10b` | `falcon3:10b` | 10.3 |  |
| solver | olmo2-13b | ollama | `olmo2:13b` | `olmo2:13b` | 13.7 |  |
| solver | qwen2.5-14b | ollama | `qwen2.5:14b` | `qwen2.5:14b` | 14.7 |  |
| solver | phi4-14b | ollama | `phi4:14b` | `phi4:14b` | 14.7 |  |
| solver | allam-2-7b | groq | `allam-2-7b` |  | 7.0 |  |
| solver | mistral-nemo-12b | mistral | `open-mistral-nemo-2407` | `mistral-nemo:12b` | 12.2 |  |
| solver | gpt-oss-20b | groq | `openai/gpt-oss-20b` |  | 21.0 | yes |
| solver | mistral-small-24b | mistral | `mistral-small-2501` | `mistral-small:24b` | 23.6 |  |
| solver | gemma-4-26b | google | `gemma-4-26b-a4b-it` |  | 26.0 | yes |
| solver | qwen3.8-27b | groq | `qwen/qwen3.8-27b` |  | 27.0 |  |

### Benchmark datasets (Hugging Face revisions, pinned)

| Dataset | Revision |
|---|---|
| folio | `04c740613c4973cdecfce8b198d12dda85828e1d` |
| gsm8k | `740312add88f781978c0658806c59bc2815b9866` |
| logiqa | `fa9f9918fa81eca088805c1395d7f592f7755ae0` |
| mmlu | `c30699e8356da336a370243923dbaf21066bb9fe` |

### Python packages (exact pins from `requirements.txt`)

```
numpy==2.5.3
pandas==3.0.5
scipy==1.18.1
statsmodels==0.15.0
requests==2.34.2
PyYAML==6.0.3
matplotlib==3.11.2
reportlab==5.0.1
datasets==5.1.0
huggingface_hub==2.3.0
pytest==9.1.1
```

`requirements.lock` holds all 57 packages (these and the ones that they need) with the SHA-256 of every file.

<!-- AUTO:END -->
