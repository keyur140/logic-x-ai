# Status and timeline

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 16, "rankSpacing": 28, "padding": 8}}}%%
flowchart LR
    A["26 Oct<br/>2026<br/>Design"] --> B["Nov<br/>Two<br/>pilots"] --> C["27 Nov<br/>Plan<br/>registered"] --> D["15 Dec<br/>Final run<br/>starts"] --> E["Mar 2027<br/>Results<br/>(expected)"]
    classDef done fill:#257de0,color:#fff,stroke:#257de0
    classDef now fill:#6a4ce2,color:#fff,stroke:#6a4ce2
    classDef next fill:transparent,stroke:#6a4ce2,stroke-dasharray:4 3
    class A,B,C done
    class D now
    class E next
```

| Date (2026) | Step |
|---|---|
| 26 Oct | Idea turned into a computational design; all main design decisions made by the author |
| 7–21 Nov | Pilot on Groq free tier (3 models, development items): found a ceiling on easy deduction |
| 25–26 Nov | v0.2.1: 4 difficulty levels added; re-pilot confirms levels 3–4 pull strong models off the ceiling |
| 27 Nov | Study frozen (commit `474d0bc`), preregistered on OSF: https://osf.io/6h89j/, DOI 10.17605/OSF.IO/6H89J |
| 3–4 Dec | All project files published unzipped as OSF supplement https://osf.io/8yvuz/ (DOI 10.17605/OSF.IO/8YVUZ), linked from 6h89j; wiki pages on GitHub |
| 4 Dec | v0.3.0: code licence AGPL-3.0-only + optional commercial licence, KP26 Research Lab name; no method change (deviation D17), re-frozen |
| 10 Dec | Reproducibility files added (REPRODUCE.md, SHA256SUMS.txt, automatic check). GitHub release v0.3.0 archived on Zenodo, DOI 10.5281/zenodo.25074008 |
| 15 Dec | **Confirmatory run started**: free GitHub Actions runners (local models), a free Kaggle GPU (largest model) and the free Groq and Google APIs. Same frozen study; only where the models run changed (deviation R1). Later that day the GitHub jobs were split so a helper AI's daily limit no longer holds up the other models, and the local models were limited to 6 jobs at a time to keep the load on GitHub modest (R1 update). See [Confirmatory run (live)](Confirmatory-run) |
| 17–19 Dec | Both helper AIs finished (17 and 18 Dec). The largest local model, mistral-small-24b, finished on the Kaggle GPU (19 Dec). See [Confirmatory run (live)](Confirmatory-run) |
| 21–22 Dec | Runtime fixes only: memory, the check for "finished", and full use of the free daily limits. The questions, models and settings did not change. 17 of the 28 models are complete ([Live progress](Live-progress)) |
| 24 Dec | 87% of all answers are in, 20 of the 28 models are complete ([Live progress](Live-progress) has the newest count) |
| 25 Dec | New on GitHub: a [live page](https://keyur140.github.io/logic-x-ai/), the author's [30 decisions](https://github.com/keyur140/logic-x-ai/blob/main/DECISIONS.md), this wiki's [FAQ](FAQ), [Check it yourself](Check-it-yourself) and [KP26 checklist](KP26-checklist). [Release v0.3.0](https://github.com/keyur140/logic-x-ai/releases/tag/v0.3.0) now holds the study zip, its SHA-256 and a signed build proof. One set-up for everyone: a lock file with the SHA-256 of every package, and a Dockerfile |
| 31 Dec | 92% of all answers are in, 24 of the 28 models are complete. Of the models on GitHub's machines only phi4-14b is still running. A new monthly job saves the finished answers again, because GitHub deletes saved files after 90 days. The final run was rehearsed with made-up answers, which found and corrected a mistake in the statistics code before any score was looked at (deviation R2) |
| End of Feb 2027 (expected) | All answers in. Final run over the merged answers, then the results report, the confirmatory data with its own DOI, and the paper |

Any change after the freeze is logged in `DEVIATIONS.md` with its reason.

## Known issues, fixed at the next re-freeze
These files are frozen, so they can't change without a new freeze:
- `README.md` and `pyproject.toml` say Python 3.11+, but the pinned packages need **Python 3.12+**. `REPRODUCE.md` and this wiki already say 3.12.
- `README.md` and `CITATION.cff` get the Zenodo DOI, and `README.md` gets a link to `REPRODUCE.md` and `DECISIONS.md`.
- `ISSUES.md` (I7) names extra accounts as a way to get more free requests. That sentence will be removed.
- Deviations R1 and R2 move from `fullrun/DEVIATIONS_RUN.md` into `DEVIATIONS.md`.
- `src/logicxai/tables.py` lists the two helper AIs in alphabetical order, so the statistics take the wrong one as the main helper. The final run corrects this from outside (deviation R2). The line itself will be corrected.
- The preregistration says 150 of the 300 hard puzzles get a planted error. The registered code plants 144, because half of each block of 25 puzzles is rounded down to 12. A note goes into `DEVIATIONS.md`.
