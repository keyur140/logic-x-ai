# Confirmatory run (live)

*Started 15 December 2026. This page shows where the registered study is running and how to follow it.*

## In one paragraph
The registered study asks 28 open AI models about 239,000 questions. **Nothing about the study itself changed.** The code is frozen (`MATCHES_FREEZE`), and the puzzles, seed (20261026), prompts and settings are all the same. Only *where* the models run changed. That is logged as deviation R1 in [`fullrun/DEVIATIONS_RUN.md`](https://github.com/keyur140/logic-x-ai/blob/main/fullrun/DEVIATIONS_RUN.md). Cost: **USD 0**.

## Where each part runs
| Part | Models | Where | Limit |
|---|---|---|---|
| Helper AIs (assistants) | gpt-oss-120b (Groq), Gemma 4 31B (Google) | Free APIs, one GitHub job each (`assist-…`) | Groq free tier: 100 requests a day per model per account |
| API solvers | allam-2-7b, gpt-oss-20b, qwen3.8-27b (Groq), Gemma 4 26B (Google) | Free APIs, one GitHub job side by side (`api-solvers`) | Same daily limits, so about 6 weeks |
| 23 local solvers | 22 Ollama models (0.36B to 14.7B) + mistral-nemo-12b | Free GitHub Actions runners (4 CPU cores each), one job per model, **at most 6 at a time**, in rounds | About 7 words a second for a 7B model |
| Largest local solver | mistral-small-24b | Free Kaggle notebook, 2 × NVIDIA T4 GPU | 30 GPU hours a week |

Both Mistral models use their registered Ollama fallback everywhere. The Mistral API can't be reached from the author's cloud workspace, and this way the two models stay consistent.

Only the two `assist-…` jobs ever call a helper AI, so each helper reply is made exactly once. Every other job reads the helper replies from the saved answers. When a helper AI has all its replies, every unfinished job is started again so it can use them. (This split was made on 15 Dec 2026, after the first round showed that one job for all API work let the Groq daily limit block everything behind it.)

**Why at most 6 local jobs at a time:** GitHub's free machines are meant for building, testing and publishing a repository's software. Heavy nonstop use for anything else can get jobs stopped or Actions restricted on an account, and running a study there is a grey area. So the author chose a modest load (15 Dec 2026). The small models (up to 4 jobs) and the 9-14B models (up to 2 jobs) run in separate lanes, so the slow ones never hold up the rest, and each job saves its answers every 80 minutes, so a lost machine loses little. The local models still finish in about 2 to 3 weeks, well before the API models.

## How the answers come together
1. Each machine runs the registered `full` profile for its own models. Every answer is saved in an **answer cache**: one file per question, named by the SHA-256 of the exact request.
2. When every part is finished, the confirmatory run is started once more with the **unchanged frozen config**. Every answer then comes from the cache, so the final run is exactly the registered pipeline: quality gates, scoring, analysis and report.
3. The answer cache, every log line, and the fingerprint (digest) of every local model's weights are deposited with the results.

## Follow the progress
- **GitHub:** [Actions → fullrun (API models)](https://github.com/keyur140/logic-x-ai/actions/workflows/fullrun.yml) and [Actions → fullrun (local models)](https://github.com/keyur140/logic-x-ai/actions/workflows/fullrun-local.yml). Each job is one model (or `assist-…` / `api-solvers`). A job is finished when it uploads `done-<job>`: every helper reply was there and no answer failed.
- **How to repeat it yourself:** [`REPRODUCE.md`](https://github.com/keyur140/logic-x-ai/blob/main/REPRODUCE.md), step 5.

## Why it takes about 6 weeks
In December 2026, Groq cut its free tier to 100 requests a day per model per account. In November it was about 1,000. Each Groq model needs about 8,500 answers. The author chose to stay free and keep the registered models and providers exactly as they are, rather than pay or swap providers (decision of 15 Dec 2026). The local models should be finished in about 2 to 3 weeks (at most 6 jobs at a time), so the API part sets the pace. Expected finish: **late January 2027**.

## What happens after
1. Final run over the merged answers: results, figures, and an easy-language report PDF.
2. Confirmatory data deposited openly with its own DOI, and a new code release archived on Zenodo.
3. Results paper, written up with every deviation listed.
