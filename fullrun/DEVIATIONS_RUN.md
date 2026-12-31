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
  account, so this part takes about 6 weeks. The author chose to stay free (15 Dec 2026).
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

### R1 update (21 and 22 Dec 2026): helper replies, answers Ollama cuts off, and runtime fixes

No solver scores had been looked at when this was written. One line in the public job logs does say something about the
answers: when a model has finished, it gives the number of its modes that the registered checks G2 and G3 leave out (a
count, not a score). It was noticed on 22 Dec during a check of the logs. Nothing was changed because of it.

**The registered rule for helper replies was applied; nothing was changed or re-asked.** Both helper AIs are finished.
A scripted reply that fails its checks on all 6 tries is left out for that helper only (preregistration 5.4):

| Helper | Finished | Usable | Easy maths | Creative | Hard deduction | Catch | G4 | G5 (limit .65) |
|---|---|---|---|---|---|---|---|---|
| gpt-oss-120b (primary) | 17 Dec | 558 of 564 | 200 of 200 | 40 of 40 | 294 of 300 (142 planted, 152 clean) | 24 of 24 | pass | .61, pass |
| Gemma 4 31B (replication) | 18 Dec | 279 of 564 | 200 of 200 | 40 of 40 | 38 of 300 (4 planted, 34 clean) | 1 of 24 | pass | .76, **fail** |

- Why Gemma's replies failed (285 items, 1,710 tries): 989 were shorter than the registered 450 characters; 718 had no
  final answer (713 of them were empty, because the hidden thinking used up the whole allowance of 5,120 tokens); 2 used
  a leak word; 1 had the wrong number of steps. The re-pilot check of Gemma with the fixed reply shape (D13) had not
  finished before the freeze, so this was not known in advance.
- Effect: the primary helper decides H1 and H4 as registered and is not affected. The Gemma replication of H2 (easy
  maths) is complete. The Gemma replication of H1 and H4 rests on very few items, carries the registered G5 caution, and
  can hardly confirm or contradict the main result.
- Decision (the author, 22 Dec 2026, before any solver score was looked at): keep the registered plan. No third helper
  is added and no helper reply is asked again.
- Each solver is asked 7,621 questions instead of the planned 8,494: (558 + 279) x 3 modes with a helper, plus 5,110 alone.

**Answers Ollama cuts off.** Ollama stops a model that repeats one token without end and returns the error
"prediction aborted, token repeat limit reached" instead of a text. Temperature is 0 and the seed is fixed, so asking
again normally ends the same way: smollm2-360m lost the same 9 answers in all 12 of its turns, and gemma2-2b the same 6
in six turns. But on 22 Dec, 3 of gemma2-2b's 6 came through in one turn, and a fourth in the next turn on its second
try. So asking again helps now and then; why is not tested. **11 answers are missing now** (9 and 2). From this change
on, a job stops asking after the registered 6 tries in one turn and marks the model as finished. The final run asks for
these answers once more. What is still missing then stays missing, and the registered code counts it as an API-level
failure (gate G3 allows up to 10%; here it is about 0.1% of a model's questions). Without this rule, these two models
could never be marked as finished. Any other kind of failure still keeps a model open.

**Runtime only (no request, model or decoding setting changed):**
- **Why runners were lost: now found.** Ollama's model server keeps earlier prompts in memory for reuse, up to 8,192 MiB
  by default (its own log says so). The memory logs of the local jobs show this growth, up to 8 GB in the first hours
  and then flat. The 13-14B jobs reached 19 to 21 GB, more than a runner's 16 GB. The extra swap of 15 Dec let most of
  them finish their turns, but phi4-14b still lost its runner on 20 and 21 Dec (the answers of its first 80 minutes
  were saved). From this change on, the local jobs switch this memory off (`LLAMA_ARG_CACHE_RAM=0`) and start Ollama
  afresh before each 80-minute part.
- Test of that switch (real Ollama 0.40.25, 4 CPU cores, the study's own 'careful' questions in the same order):
  47 of 47 answers were identical, character by character (35 of smollm2-360m and 12 of llama3.2-3b, 5,820 output
  tokens). It also costs no time: 41% (on) and 40% (off) of the prompt tokens were reused with the first model, 44% and
  44% with the second, because neighbouring questions share their beginning anyway.
- Local jobs use the registered 6 tries per answer again. (They used 1 while helper replies were still missing, because
  every missing reply would have been waited for in vain.)
- The check for "finished" read the folder of a turn's first part instead of its last (since 15 Dec, evening). A model
  that finished in a later part needed one more short turn to be marked. No answer was affected.
- **One Ollama version from now on.** Every turn used to install the newest Ollama (0.40.22 on 15 Dec, 0.40.24 on 19 Dec,
  0.40.25 on 21 Dec), and a new version can change a text slightly. From this change on every local job uses 0.40.25.
  The job log now shows the version, the SHA-256 digest of the weights, and how many answers are saved.
- **Question sets that could not be loaded.** Every job loads the four public benchmarks from Hugging Face (pinned
  revisions). On 22 Dec Hugging Face refused one job (llama3.1-8b, HTTP 429 "too many requests"). The frozen code then
  goes on without the benchmarks, so that turn asked only its other questions, and the benchmark questions stay open
  for a later turn. The check for "finished" did not look at this, so in the worst case a model could have been marked
  as finished without its benchmark questions. That never happened: in the logs of all jobs this refusal appears only
  once, and each of the 11 models marked as finished had all 7,621 questions asked and answered in its last turn. (Jobs
  that lost their runner left no log, but such a job cannot mark a model as finished.) Now a model only counts as
  finished when all 11 question sets were loaded in full, a job asks Hugging Face again before it goes on without
  them, and later parts of a job reuse the copy of the first part.
- **The free daily limit of Groq is now used in full.** Groq gives back one request every 14.4 minutes per key and model
  and saves up to 100. Until now the API job ran all day and waited for single requests, and all its workers could wait
  for the same key while the other key stayed full. A look at the limits on 22 Dec showed 95 and 99 of 100 requests
  unused on one key for two of the three Groq models; the job got about 480 answers a day instead of the possible 600.
  Now a turn uses up what both keys have saved, stops, and the schedule starts the next turn (GitHub starts it 2 to 4
  times a day). This also frees a GitHub machine for about 22 hours a day. Tested with a stand-in for the Groq API.
  First day: the new job collected 270 answers in two short turns. On one of the two keys, the requests for qwen3.8-27b
  were used up all day, but not by this study. So this model gets 100 answers a day instead of 200 for now, and may need
  until late February 2027. That changes only how long the run takes.
- **Live progress page.** The wiki page "Live progress" counts the saved answers of every model a few times a day
  (`fullrun/progress.py`). It reads only the line with the number of answers from the public job logs, never an answer.
- The lane of the 9-14B models has its own backup schedule.
- mistral-small-24b is complete: three Kaggle sessions (15, 15 and 19 Dec), 7,546 saved answers for all 7,621 questions
  (75 questions share a request with another one), 0 failures. The files are in `fullrun/seed/runs/`.
- Fingerprints (SHA-256) of the two sets of helper replies that every solver reads, as printed in the job logs:
  gpt-oss-120b `183a57b084ab1c67a33d3a259018c9c42da0e9780b90b4414f478b0db2d688b0` (722 files),
  Gemma 4 31B `e613c9b559719ed2464f8d1609c1bbe3b76b5853c53b517421b2d1ac5c32f8d7` (2,037 files).

**Clarification of the registration text.** The preregistration says 150 of the 300 hard-deduction items get a planted
error. The registered code plants an error in half of each block of 25 items (4 levels x 3 answers = 12 blocks) and rounds
12.5 down to 12, so 144 items are planted and 156 are clean. This is how the frozen code has always worked; nothing was changed.

### R1 update (24 Dec 2026): why qwen3.8-27b gets fewer answers, and tidier workflows. Still scheduling only

No solver scores had been looked at when this was written.

- **qwen3.8-27b shares one of its two free limits with other studies of the author.** They ask the same model with the
  same Groq key. So this study gets about 100 of its answers a day instead of 200, and it will probably
  be the last model to finish, in February 2027. Models, questions and settings stay as registered.
- **Fixed versions of GitHub's own tools.** The jobs now name the exact commit of every action they use (checkout,
  setup-python, upload-artifact, download-artifact). They are the same versions that ran before this change. Each job
  also gets only the permissions that it needs.
- **The live counts also come as data and as a picture** (`progress.json` for the live web page, `progress.svg` for the
  front page). They are made by the same script from the same numbers of answers, never from an answer or a score.

### R1 update (31 Dec 2026): the saved answers are renewed every month. Storage only

No solver scores had been looked at when this was written.

- **GitHub deletes saved files after 90 days.** The answers of every finished model are kept as such files. The first
  helper replies would be deleted on 15 March 2027 and the first finished models on 18 March, only about two weeks after
  the last expected answer. A new job (`.github/workflows/keep-answers.yml`) now saves every finished part again once a
  month, which starts the 90 days anew. It first checks that no answer is missing. It asks no model, changes no answer
  and looks at no score.
- **The run logs are kept in the same way**, all in one file. They show which Ollama version and which exact model
  weights (SHA-256) answered in every turn.
- **Where the run stands:** 24 of the 28 models are complete, with 92% of all answers. Of the 23 local models only phi4-14b
  is still running. allam-2-7b and gpt-oss-20b should be ready in late January 2027, and qwen3.8-27b, the last one, around
  the end of February 2027.

## R2 (31 Dec 2026): which helper decides the hypotheses. The frozen code did not do what is registered

No solver scores had been looked at when this was written.

**Registered:** gpt-oss-120b is the primary helper, and its results decide the hypotheses. Gemma 4 31B is the
replication (preregistration 4.1 and 5.2, deviation D11).

**What the frozen code does:** the analysis takes the first helper in its table as the primary one, and the table lists
the helpers by name in alphabetical order (`sorted` in `src/logicxai/tables.py`, line 90). In the real study that is
gemma-4-31b. So the frozen code alone would have decided the hypotheses with the replication helper, of which only 38 of
300 hard-deduction replies are usable (4 of them with a planted error).

**How it was found:** in the first full-size rehearsal of the final run on 31 Dec 2026, with made-up answers to the
registered questions. No model was asked and no real answer was scored. The tests and the 12 self-checks could not see it,
because the simulated helpers of the test profiles are called mock-assistant-a and mock-assistant-b: there the
alphabetical order is the registered order.

**What we do:** the frozen code stays as it is, with the same SHA-256. The final run is started with
`python fullrun/final_run.py run`. This is the registered command with one correction from outside: that one `sorted` now
returns the helpers in the order of `configs/study.yaml`. On the made-up answers every score, every gain and every estimate
is the same with and without the correction. Only the order of the helpers changes, and so the choice of the primary one.
(The bootstrap p-values move a little, for example from .096 to .097, because each place in the order has its own random
seed.)

**A second calculation:** `fullrun/second_look.py` computes the estimates for H1, H2 and H4 once more, from the raw
answers and without the study's code, and it takes the primary helper from the config. It is part of the checks after
the final run. On the made-up answers all six estimates (three per helper) agree to the sixth decimal, and it
rejects a run without the correction.

**Effect:** the final run does what was registered. No question, answer, test or threshold changes. The line in the code
itself is corrected at the next re-freeze.

### Smaller differences between the registered text and the frozen code

After this finding the analysis code was compared with sections 4 and 5 of the preregistration, point by point. These
differences don't change how H1 and H4 are tested. The final run keeps what the frozen code does, and its result counts.
`fullrun/registered_extras.py` computes the rest from the finished run, with the same frozen statistics functions, and
both versions are reported. If a hypothesis gets another answer in one of the other versions, the report says so right
next to the result. The script was written and tested on made-up answers before any score was looked at. In every use it
first has to get the run's own results again, and `second_look.py` checks its new H1, H2 and H4 estimates.

| Registered text | Frozen code | In the results |
|---|---|---|
| H2 is adjusted for knowledge and size (5.1) | It also has the `thinking` control, like H1 | Both |
| The two always-thinking models don't enter the within-model tests S6 and S7 (4.1) | They do, but with only one unit each their deviation is zero: same slope, slightly different standard error | Both |
| Sensitivity analysis without unreadable answers (5.5) | Missing | Added |
| Gate G2 for any multiple-choice family, gate G3 for any task family (5.4) | G2 doesn't look at MMLU, G3 doesn't look at the lists of the creative task | Added: how many more solvers this would leave out, and H1, H2 and H4 without them |
| Specification curve with all modes (5.6) | Leaves out the two always-thinking models, whose mode is called "pooled" | Both |
| Exploratory results by difficulty level, model family, belief bias, and local or API route (5.6) | Missing, except one correlation with belief bias | Added, labelled exploratory |
| Fixed words: a non-significant H2 is "inconclusive"; a result "replicates" with the same sign and p < .05; fewer than 20 models are "underpowered" (1.3, 5.2, 5.4) | The report only says "Supported" or "Not supported" | The registered words |

**Same numbers in every repeat.** Python mixes the order of sets anew in every start. This moved the 16th digit of a few
averages of the creative task from run to run. The final run is therefore started with `PYTHONHASHSEED=0`. Two runs over
the same made-up answers then gave the same files, byte for byte, except the four that hold times (manifest, log and the
two reports).
