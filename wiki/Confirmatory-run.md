# Confirmatory run (live)

*Started 15 December 2026. This page shows where the registered study is running and how to follow it.*

## In one paragraph
The registered study asks 28 open AI models about 213,000 questions (about 238,000 were planned; see Progress). **The registered plan has not changed.** The code is frozen (`MATCHES_FREEZE`), and the puzzles, seed (20261026), prompts and settings are all the same. Two things are different, and both are logged in [`fullrun/DEVIATIONS_RUN.md`](https://github.com/keyur140/logic-x-ai/blob/main/fullrun/DEVIATIONS_RUN.md): *where* the models run (R1), and a mistake in the statistics code that the final run corrects, so that the registered main helper decides the hypotheses (R2). Cost: **USD 0**.

## Progress
[![Live count of the saved answers of all 28 models](https://raw.githubusercontent.com/wiki/keyur140/logic-x-ai/progress.svg)](Live-progress)

**[Live progress](Live-progress)** shows how many answers every model has saved. That page and the picture above update themselves a few times a day. On 31 December 2026, 92% of all answers were in and 24 of the 28 models were complete.

Both helper AIs are finished:

| Helper AI | Finished | Replies that passed the registered checks |
|---|---|---|
| gpt-oss-120b (main) | 17 Dec | 558 of 564 |
| Gemma 4 31B (replication) | 18 Dec | 279 of 564 (all 240 easy maths and creative ones, 38 of 300 hard puzzles, 1 of 24 catch items) |

**Answers that Ollama cuts off.** Two very small models sometimes repeat themselves without end, and Ollama then stops them. 11 of their 15,092 answers are missing for this reason (9 of smollm2-360m, 2 of gemma2-2b), even after the 6 registered tries. The final run asks for them once more.

**What this means for the Gemma replication.** The registered rule leaves out a helper reply that fails its checks on all 6 tries, for that helper only. The main helper is not affected, and it decides the main hypotheses (H1 and H4) as planned. Repeating H2 (easy maths) with Gemma works in full. Repeating H1 and H4 with Gemma rests on very few puzzles, so that part will be weak and carries the registered caution label. The author decided on 22 December 2026, before any score was looked at, to keep this registered plan and not to add a third helper. Because questions that need a missing reply are skipped, each model answers 7,621 questions instead of 8,494. Details: [`fullrun/DEVIATIONS_RUN.md`](https://github.com/keyur140/logic-x-ai/blob/main/fullrun/DEVIATIONS_RUN.md).

**A fix along the way.** The 9-14B models used to run out of memory. The cause: Ollama keeps up to 8 GB of earlier prompts in memory to save time. That is now switched off, and a test gave identical answers with and without it.

## Where each part runs
| Part | Models | Where, and what limits it |
|---|---|---|
| Helper AIs (assistants) | gpt-oss-120b (Groq), Gemma 4 31B (Google) | Free online services, one GitHub job each (`assist-…`). Groq: 100 requests a day per model and account |
| API solvers | allam-2-7b, gpt-oss-20b, qwen3.8-27b (Groq), Gemma 4 26B (Google) | Free online services, one GitHub job (`api-solvers`). The same daily limits, so this part sets the pace |
| 23 local solvers | 22 Ollama models (0.36B to 14.7B) + mistral-nemo-12b | Free GitHub Actions runners (4 CPU cores each), one job per model, **at most 6 at a time**, in rounds. About 7 tokens (roughly 5 words) a second for a 7B model |
| Largest local solver | mistral-small-24b | Free Kaggle notebook, 2 × NVIDIA T4 GPU, 30 GPU hours a week. Finished on 19 Dec |

Both Mistral models use their registered Ollama fallback everywhere. The Mistral API can't be reached from the author's cloud workspace, and this way the two models stay consistent.

Only the two `assist-…` jobs ever call a helper AI, so each helper reply is made exactly once. Every other job reads the helper replies from the saved answers. When a helper AI has all its replies, every unfinished job is started again so it can use them. (This split was made on 15 Dec 2026, after the first round showed that one job for all API work let the Groq daily limit block everything behind it.)

**Why at most 6 local jobs at a time:** GitHub's free machines are meant for building, testing and publishing a repository's software. Heavy nonstop use for anything else can get jobs stopped or Actions restricted on an account, and running a study there is a grey area. So the author chose a modest load (15 Dec 2026). The small models (up to 4 jobs) and the 9-14B models (up to 2 jobs) run in separate lanes, so the slow ones never hold up the rest, and each job saves its answers every 80 minutes, so a lost machine loses little. On 31 December 2026 only one of the 23 local models, phi4-14b, was still running.

## How the answers come together

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 16, "rankSpacing": 28, "padding": 8}}}%%
flowchart TB
    F["Frozen study<br/>questions, prompts, settings"] --> A["Free online services<br/>4 models + 2 helpers"]
    F --> B["Free GitHub machines<br/>23 models"]
    F --> C["Free Kaggle GPU<br/>1 model"]
    A --> S["One answer store<br/>each answer has a fingerprint"]
    B --> S
    C --> S
    S --> R["Final run, once<br/>checks, scores, analysis"] --> P["Report and data<br/>with a DOI"]
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6a4ce2,color:#fff,stroke:#6a4ce2
    class F,S a
    class R,P b
```
1. Each machine runs the registered `full` profile for its own models. Every answer is saved in an **answer cache**: one file per question, named by the SHA-256 of the exact request. GitHub deletes saved files after 90 days, so once a month a small job saves every finished part and the run logs again ([`keep-answers.yml`](https://github.com/keyur140/logic-x-ai/blob/main/.github/workflows/keep-answers.yml)). It checks that no answer is missing, and it changes none.
2. When every part is finished, the confirmatory run is started once more with the **unchanged frozen config**. Every answer then comes from the cache, so the final run is exactly the registered pipeline: quality gates, scoring, analysis and report.
3. The answer cache, every log line, and the fingerprint (digest) of every local model's weights are deposited with the results.

## Follow the progress
- **GitHub:** [Actions → fullrun (API models)](https://github.com/keyur140/logic-x-ai/actions/workflows/fullrun.yml) and [Actions → fullrun (local models)](https://github.com/keyur140/logic-x-ai/actions/workflows/fullrun-local.yml). Each job is one model (or `assist-…` / `api-solvers`). A job is finished when it uploads `done-<job>`: all question sets were loaded, every helper reply was there and no answer is still open.
- **How to repeat it yourself:** [`REPRODUCE.md`](https://github.com/keyur140/logic-x-ai/blob/main/REPRODUCE.md), step 5.

## Why it takes so long
In December 2026, Groq cut its free tier to 100 requests a day per model per account. In November it was about 1,000. Each Groq model needs about 7,600 answers. Groq gives back one request every 14.4 minutes per model and account and saves up to 100, so the API job uses up what has been saved, stops, and starts again 2 to 4 times a day. The author chose to stay free and keep the registered models and providers exactly as they are, rather than pay or swap providers (decision of 15 Dec 2026). The local models are almost finished, so the API part sets the pace. allam-2-7b and gpt-oss-20b should be ready in late January 2027. qwen3.8-27b gets about 100 requests a day instead of 200, because other studies of the author share one of its two free limits. Expected finish of the whole run: **around the end of February 2027**.

## What happens after
1. The final run over the merged answers, in [one job](https://github.com/keyur140/logic-x-ai/actions/workflows/final-run.yml) that starts only when every answer is there (apart from the 11 cut-off ones): results, figures, and an easy-language report PDF.
   - It was rehearsed in full size on 31 Dec 2026 with made-up answers: 213,388 questions, about 3 minutes.
   - The rehearsal found a mistake in time. The frozen statistics code took the replication helper (Gemma 4 31B) as the main one. The final run uses gpt-oss-120b, as registered. This is [deviation R2](https://github.com/keyur140/logic-x-ai/blob/main/fullrun/DEVIATIONS_RUN.md), written before any score was looked at.
   - A second calculation, without the study's code, checks the main numbers. Another script adds the registered analyses that the frozen code lacks.
2. Confirmatory data deposited openly with its own DOI, and a new code release archived on Zenodo. Only the text of the four public question sets stays out, because they keep their own licences. One command loads the same questions again and checks their SHA-256.
3. Results paper, written up with every deviation listed.
