<p align="center"><img src="https://raw.githubusercontent.com/keyur140/logic-x-ai/main/.github/assets/banner.svg" alt="Logic × AI: who gains most from AI? A KP26 Research Lab project" width="100%"></p>

<p align="center">
<a href="https://keyur140.github.io/logic-x-ai/"><img src="https://img.shields.io/badge/live%20page-open-6a4ce2" alt="Live page"></a>
<a href="https://osf.io/6h89j/"><img src="https://img.shields.io/badge/OSF-preregistered%206h89j-00b894" alt="Preregistered on OSF: 6h89j"></a>
<a href="https://doi.org/10.5281/zenodo.25074008"><img src="https://img.shields.io/badge/DOI-10.5281%2Fzenodo.25074008-1682d4" alt="DOI of the code: 10.5281/zenodo.25074008"></a>
<a href="https://github.com/keyur140/logic-x-ai/actions/workflows/tests.yml"><img src="https://github.com/keyur140/logic-x-ai/actions/workflows/tests.yml/badge.svg?branch=main" alt="tests"></a>
<a href="https://github.com/keyur140/logic-x-ai/actions/workflows/repro-check.yml"><img src="https://github.com/keyur140/logic-x-ai/actions/workflows/repro-check.yml/badge.svg?branch=main" alt="freeze and fingerprints"></a>
<a href="https://scorecard.dev/viewer/?uri=github.com/keyur140/logic-x-ai"><img src="https://api.scorecard.dev/projects/github.com/keyur140/logic-x-ai/badge" alt="OpenSSF Scorecard"></a>
<a href="https://github.com/keyur140/logic-x-ai/wiki/KP26-checklist"><img src="https://img.shields.io/badge/KP26%20checklist-19%20of%2020-257de0" alt="KP26 Method checklist: 19 of 20"></a>
<a href="https://github.com/keyur140/logic-x-ai/blob/main/COPYRIGHT.md"><img src="https://img.shields.io/badge/code-AGPL--3.0%20%2B%20commercial-666666" alt="Code: AGPL-3.0 or a commercial licence"></a>
<a href="https://github.com/keyur140/logic-x-ai/blob/main/COPYRIGHT.md"><img src="https://img.shields.io/badge/docs%20%26%20data-CC%20BY%204.0-f47230" alt="Documents and data: CC BY 4.0"></a>
<a href="https://orcid.org/0009-0008-5261-043X"><img src="https://img.shields.io/badge/ORCID-0009--0008--5261--043X-a6ce39" alt="ORCID 0009-0008-5261-043X"></a>
</p>

**A preregistered study with 28 free, open-weight AI models. No people take part. Cost: USD 0.**

**KEYUR SHAILESHKUMAR PATEL**, KP26 Research Lab (independent) · ORCID [0009-0008-5261-043X](https://orcid.org/0009-0008-5261-043X)<br>
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher<br>
*Conducted independently; not an official Brunel University London project.*

## In plain words

Some studies say AI helps the weakest most. Others say it helps the strongest most. This study tests one rule that could
explain both: **AI narrows the gap when its work is easy to check. It widens the gap when AI can be wrong, because good
reasoners catch its mistakes.**

To test it, AI models of very different sizes solve puzzles, alone and with a stronger AI helper. On half of the hard
puzzles the helper makes one small, planted mistake. Then the study asks: do the models that reason best gain the most
from the helper? And is that because they notice the mistake?

<p align="center"><img src="https://raw.githubusercontent.com/keyur140/logic-x-ai/main/.github/assets/idea.svg" alt="Sketch of the prediction, not a result: on work that is easy to check all solvers gain about the same from AI; when AI can be wrong, good reasoners gain more" width="640"></p>

**[Can you catch the AI's mistake? Try one puzzle on the live page.](https://keyur140.github.io/logic-x-ai/#puzzle)**

## Where it stands

<p align="center"><a href="https://github.com/keyur140/logic-x-ai/wiki/Live-progress"><img src="https://raw.githubusercontent.com/wiki/keyur140/logic-x-ai/progress.svg" alt="Live count of the saved answers of all 28 models" width="640"></a></p>

| When | What |
|---|---|
| ✅ 27 Nov 2026 | Plan frozen and registered on OSF, before any real data existed |
| ✅ 4 Dec 2026 | Version 0.3.0: new licence, same study |
| ▶️ Since 15 Dec 2026 | Final run. The picture above counts its answers by itself, a few times a day |
| ⏳ February 2027 (expected) | Last answer. Then all scores are made at once, in one run |

**There are no results yet.** Nobody looks at a score before the last answer is in, the author included.

## The study in one picture

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 16, "rankSpacing": 28, "padding": 8}}}%%
flowchart TB
    Q["1,994 puzzles<br/>and questions"] --> A["28 AI models<br/>solve puzzles alone"]
    Q --> B["The same models<br/>with an AI helper"]
    H["The helper makes one<br/>planted mistake on half<br/>of the hard puzzles"] --> B
    A --> L["How well does<br/>each model reason?"]
    A --> G["Gain = with helper<br/>minus alone"]
    B --> G
    B --> C["Did it notice<br/>the mistake?"]
    L --> T{"Do good reasoners<br/>gain more, and why?"}
    G --> T
    C --> T
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6a4ce2,color:#fff,stroke:#6a4ce2
    classDef c fill:#c2410c,color:#fff,stroke:#c2410c
    class Q,A,B a
    class L,G,C b
    class H,T c
```

| | The claim that is tested | Role |
|---|---|---|
| **H1** | When the helper makes a planted mistake, models that reason better gain more from it | Main test |
| **H4** | They gain more *because* they catch the mistake | Main test |
| **H2** | On easy maths that anyone can check, reasoning makes little difference | Second test |
| **H3** | Models that find valid and rare conclusions alone also gain more originality with AI | Exploratory |

Every answer is checked by code, never by a person or another AI. If the claims fail, that is reported just as clearly.

## Check it yourself

In your browser: the [live page](https://keyur140.github.io/logic-x-ai/#check) compares every frozen study file with its
fingerprint. On your computer (Python 3.12 or newer):

```bash
git clone https://github.com/keyur140/logic-x-ai && cd logic-x-ai
sha256sum -c --quiet SHA256SUMS.txt && echo "every file is unchanged"
pip install -r requirements.txt && pip install -e .
python -m logicxai status                      # MATCHES_FREEZE: the plan is still the registered one
python -m pytest -q                            # 45 tests
python -m logicxai run --profile mock_quick    # the whole study in small, with made-up models
```

What each step proves: [Check it yourself](https://github.com/keyur140/logic-x-ai/wiki/Check-it-yourself). To repeat the
whole study: [`REPRODUCE.md`](https://github.com/keyur140/logic-x-ai/blob/main/REPRODUCE.md).

## Find your way

| You want | Go to |
|---|---|
| The study explained step by step | [Wiki](https://github.com/keyur140/logic-x-ai/wiki) · [FAQ](https://github.com/keyur140/logic-x-ai/wiki/FAQ) · [Glossary](https://github.com/keyur140/logic-x-ai/wiki/Glossary) |
| Progress, right now | [Live page](https://keyur140.github.io/logic-x-ai/) · [every model](https://github.com/keyur140/logic-x-ai/wiki/Live-progress) |
| The registered plan | [OSF 6H89J](https://doi.org/10.17605/OSF.IO/6H89J) · [the text](https://github.com/keyur140/logic-x-ai/blob/main/preregistration/PREREGISTRATION.md) |
| Who decided what, and what changed | [30 decisions of the author](https://github.com/keyur140/logic-x-ai/blob/main/DECISIONS.md) · [changes to the plan](https://github.com/keyur140/logic-x-ai/blob/main/DEVIATIONS.md) · [changes during the run](https://github.com/keyur140/logic-x-ai/blob/main/fullrun/DEVIATIONS_RUN.md) · [known issues](https://github.com/keyur140/logic-x-ai/blob/main/ISSUES.md) |
| All files, with the pilot data | [OSF 8YVUZ](https://doi.org/10.17605/OSF.IO/8YVUZ) |
| Set-up, commands and the technical details | [the full README](https://github.com/keyur140/logic-x-ai/blob/main/README.md) (frozen together with the study) |
| To ask, correct or help | [open an issue](https://github.com/keyur140/logic-x-ai/issues/new/choose) · [contributing](https://github.com/keyur140/logic-x-ai/blob/main/CONTRIBUTING.md) |

## Why it matters

If the rule holds, two lines of research that seem to disagree become one, with a reason that can be measured. It would
help teachers (teach checking as part of AI literacy), AI safety (can a weaker model catch a stronger one's mistakes?) and
employers (who needs which training?). And the test kit is free for anyone to run on new models.
The limits are just as important: AI models are not people, so a study with people is the natural next step.
More: [Impact and recognition](https://github.com/keyur140/logic-x-ai/wiki/Impact-and-recognition).

## How to cite

The registered plan:

> PATEL, K. S. (2026). *Who gains most from AI? Logical reasoning as an amplifier of LLM-assisted performance: a preregistered computational study with open-weight language models* [Preregistration]. OSF. https://doi.org/10.17605/OSF.IO/6H89J

The code:

> PATEL, KEYUR SHAILESHKUMAR (2026). *Logic × AI: who gains most from AI?* (Version 0.3.0) [Computer software]. KP26 Research Lab. Zenodo. https://doi.org/10.5281/zenodo.25074008

BibTeX and more: [How to cite](https://github.com/keyur140/logic-x-ai/wiki/How-to-cite-and-AI-use), or "Cite this
repository" on this page.

## Use of AI assistance

The research idea, the research questions and every main design decision are the author's own
([the list](https://github.com/keyur140/logic-x-ai/blob/main/DECISIONS.md)). Code and documents were drafted with help
from an AI assistant (Claude, by Anthropic) under the author's direction. The author reviewed and approved all content and
takes full responsibility for it. The AI assistant is not an author.

## Licence

Code: AGPL-3.0-only, or a paid commercial licence
([`COMMERCIAL.md`](https://github.com/keyur140/logic-x-ai/blob/main/COMMERCIAL.md)). Documents, puzzles, data and reports:
CC BY 4.0. Versions up to 0.2.1, including the registered package, stay MIT.
*KP26 Research Lab is the author's personal research name. It is not a registered company.* Contact:
kp26.research.lab@gmail.com
