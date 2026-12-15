<!--
Logic x AI study (logicxai) — KP26 Research Lab
Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
ORCID: https://orcid.org/0009-0008-5261-043X
Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
              2) Independent researcher
Note: Conducted independently; not an official Brunel University London project.
License: CC BY 4.0 (this document); code AGPL-3.0-only or commercial licence (see COMMERCIAL.md).
-->
# Deviations during the confirmatory run

`DEVIATIONS.md` is a frozen file, so changes made while running the registered study are logged here. Each one will be
copied into `DEVIATIONS.md` at the next re-freeze, and reported in the results paper.

## R1 (14 Dec 2026): where the models run. Scheduling only, no method change

**Registered:** the 22 small models run in Ollama on the author's own computer, and the API models run on free tiers.

**What we do instead:** the answers are collected on several machines into one shared answer cache:
- The API models run on their registered free APIs: Groq (gpt-oss-120b, gpt-oss-20b, allam-2-7b, qwen3.8-27b) and
  Google (Gemma 4 31B and 26B). They are called from the author's cloud workspace, and later from a GitHub Actions job
  that holds the same keys as repository secrets. Groq's free tier was cut to 100 requests a day per model per
  account, so this part takes about 6 weeks. The author chose to stay free (14 Dec 2026).
- The Ollama models run on free GitHub Actions runners (4 CPU cores, `.github/workflows/fullrun-local.yml`, one job per
  model, at most 6 at a time, about 5.5 hours per turn, the answer cache kept as workflow artifacts; see the 15 Dec
  update below).
  mistral-nemo-12b runs here through its registered Ollama fallback.
- The largest model, mistral-small-24b (registered Ollama fallback), runs on a free Kaggle notebook with
  2 × NVIDIA T4 GPUs (`fullrun/kaggle_shard.py`), because it does not fit a runner's memory.
- The Mistral API is not used, because it cannot be reached from the cloud workspace. Both Mistral models therefore use
  their registered Ollama fallback everywhere, which keeps them consistent.

Each machine runs the registered `full` profile from a *shard* copy of `configs/study.yaml`
(`fullrun/make_shard_config.py`). A shard config only limits which solvers that machine runs and skips the analysis.
Everything a model sees stays the same:
- items, registered seed 20261026, prompts, decoding (temperature 0, top_p 1, seed), token limits and model ids
- the freeze must still be `MATCHES_FREEZE`, and the run refuses to start otherwise

**The confirmatory run itself** is `python -m logicxai run --profile full`, run with the unchanged frozen
`configs/study.yaml` over the merged cache, so every answer is a cache hit. It runs with no Mistral key set, so both Mistral models
read the answers of their registered Ollama fallback, exactly as in the shards. Its manifest, together with every shard's
manifest and `logs/llm_calls.jsonl`, records which machine, provider, Ollama weight digest and GPU produced each answer.

**Why:** the author asked for the run to happen in the cloud, and suggested GitHub. The cloud container has 4 CPU cores and no GPU, about
5 tokens per second for a 7B model, which would mean 2 to 3 months of running time. Many free GitHub runners in parallel, plus a free Kaggle GPU for
the largest model, finish in weeks and cost nothing.

**Possible effect:** at temperature 0, Ollama on a GPU can give slightly different text than on a CPU, from
floating-point order. Any registered machine could produce the same small difference, and it does not favour any
hypothesis. The Ollama digests are recorded so the exact weights are known.

### R1 update (15 Dec 2026): how the GitHub jobs are split. Still scheduling only

The first GitHub round showed that one job for all API work was too slow: the helper AI gpt-oss-120b waits for
Groq's daily limit, and everything after it (the Gemma 4 31B helper and the four API solvers) waited behind it.
It collected only 51 answers in 5.5 hours. Since 15 Dec 2026 the jobs are split like this:
- **`assist-gpt-oss-120b` and `assist-gemma-4-31b`**: one job per helper AI. These are the only jobs that ever call a
  helper AI, so every helper reply is made exactly once and there is one copy of it.
- **`api-solvers`**: the four API solvers (allam-2-7b, gpt-oss-20b, qwen3.8-27b on Groq; Gemma 4 26B on Google)
  side by side. It reads the helper replies from the answer cache only: its helper entries point at a small local
  server that refuses every request, so it cannot call a helper AI. The cache key does not contain the provider,
  so the cached replies are found exactly as registered.
- **One job per local model** (Ollama on the runner's CPU), as before. It reads the helper replies from the cache
  and cannot reach any API.
- A job that made progress queues its next turn at once; the 3-hourly schedule is only a backup. When a helper AI
  has all its replies, every unfinished job is started again so it can use them.
- A job only counts as finished when every helper reply was available **and** no answer failed (a failed answer is
  not saved, so it is asked again in a later turn).
- The client now waits up to 30 minutes for one answer from a local model (CPU runner or Kaggle GPU) and up to
  10 minutes for one API reply, instead of 2 minutes. A long 'careful' answer of a 14B model takes several minutes
  on a CPU, so the 2-minute wait would have cut it off every time. This changes no request and no answer.
- The finished helper replies are also printed once into their job's log, with their SHA-256, so the Kaggle GPU
  machine (which cannot read GitHub's stored files) gets byte-identical copies.
- Bug fixed the same day: a job's second turn could not restore the answers saved by its first turn (the download
  also sent the GitHub token to the file storage, which refused it), so it started again from the beginning.
  Nothing was lost or changed, only runner time. When answers are restored, the newest saved copy wins and older
  copies only add answers it lacks. If a restore fails now, the job stops instead of redoing old work.
- **Load on GitHub (the author's choice, 15 Dec 2026):** GitHub's terms say its free machines are meant for building,
  testing and publishing a repository's software, and heavy nonstop use for anything else can get jobs stopped or
  Actions restricted on the account. Running the study there is a grey area, so the author chose a modest load: the
  local models run in rounds of **at most 6 jobs at a time** (`fullrun-local.yml`, one round at a time; a new round
  starts when a round ends with progress), and the three light API jobs have their own workflow (`fullrun.yml`).
  The local models then take about 2 to 3 weeks, still well inside the 6 weeks the API models need.
- A job that is cancelled or fails after its run started still saves the answers it collected.
- **15 Dec 2026, evening (runtime only):** on the first day, 4 of the 6 jobs of the 9-14B models (falcon3-10b,
  olmo2-13b, mistral-nemo-12b, phi4-14b, qwen2.5-14b) were stopped by GitHub with "The runner has received a shutdown
  signal" after 0.5 to 5.5 hours; when that happens no later step of the job runs, so the whole turn's answers were
  lost (gemma2-9b finished its turn). The likely cause is memory (16 GB per runner), not proven. Changes: each local
  job now runs its turn in 4 parts of 80 minutes and saves the cache after each part; the runner gets 8 GB of extra
  swap; the job log shows memory and disk every 10 minutes; and the 9-14B models (`fullrun/BIG_SHARDS`) run in their
  own lane of up to 2 jobs, beside a lane of up to 4 jobs for the smaller models (still at most 6 at once), so a
  round of small models no longer waits for the slowest big model. Requests, decoding and models are unchanged.
