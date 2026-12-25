# Check it yourself

*You do not have to trust this study. Here are four ways to check it, from one minute to several weeks.*

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 16, "rankSpacing": 28, "padding": 8}}}%%
flowchart LR
    A["1 minute<br/>browser"] --> B["5 minutes<br/>computer"] --> C["10 minutes<br/>small rerun"] --> D["Weeks<br/>full study"]
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    class A,B,C,D a
```

## 1. In your browser (1 minute)

Open the [live page](https://keyur140.github.io/logic-x-ai/#check) and press **Check the files now**. Your own browser downloads every frozen study file, works out its fingerprint (SHA-256) and compares it with the frozen list. Nothing has to be installed.

**What it proves:** the questions, the prompts, the settings and the analysis are still exactly the frozen ones.
**What it does not prove:** that the plan is a good one. For that, read the [plan](https://doi.org/10.17605/OSF.IO/6H89J).

## 2. On your computer (5 minutes)

You need git and Python 3.12 or newer.

```bash
git clone https://github.com/keyur140/logic-x-ai
cd logic-x-ai
# the exact packages (stops when one has another fingerprint)
pip install --require-hashes -r requirements.lock
pip install --no-deps -e .
# every check in one go
bash tools/check_all.sh
```

The last line checks four things and ends with `ALL CHECKS PASSED`:

| It checks | You should see |
|---|---|
| Every file against its fingerprint | `files are unchanged` |
| The study against the frozen plan | `MATCHES_FREEZE` |
| Every number in the two example reports | `every number is traced` |
| The automatic tests | `45 passed` |

**With Docker** you need no Python and no packages. The first line builds the same set-up. The second line runs the same checks inside it, without internet:

```bash
docker build -t logic-x-ai .
docker run --rm --network none logic-x-ai
```

**Try to break it.** Change one letter in `configs/study.yaml` and start the real run with `python -m logicxai run --profile full`. It answers `LOCKED` and asks no model anything.

**Compare with the outside record.** The fingerprint of the registered freeze file is part of the public [OSF registration](https://osf.io/6h89j/), which nobody can edit:

```bash
sha256sum freeze/FREEZE_v0.2.1_registered.json
# 0aa24d027533cb9dda729a9fe54f5d122c0bf33f1bf49ae274ebf46fca36c909
```

Version 0.3.0 changed only the licence texts, so its own list, `freeze/FREEZE.json`, is a different file. The seven question sets have the same fingerprints in both.

## 3. Rerun it in small (10 minutes)

```bash
python -m logicxai run --profile mock_quick     # the whole study with made-up models, about 1 minute
python -m logicxai verify runs/<run id>         # every output file against its fingerprint
python -m logicxai validate                     # does the analysis find an effect only when there is one? (2 minutes)
```

The made-up models test the machinery. They say nothing about real AI models.

## 4. Repeat the study (weeks)

Everything is in [`REPRODUCE.md`](https://github.com/keyur140/logic-x-ai/blob/main/REPRODUCE.md): exact model names, data versions, seeds and commands. All answers of the final run will be published with the results, so you can also repeat only the scoring, in minutes, without asking any model again.

**Did it match, or not?** Both help. [Tell us what you got](https://github.com/keyur140/logic-x-ai/issues/new?template=reproduction.yml).
