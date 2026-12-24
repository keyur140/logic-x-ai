# Hypotheses and analysis

![What the study predicts, a sketch and not a result](https://raw.githubusercontent.com/keyur140/logic-x-ai/main/.github/assets/idea.svg)

*Left: H2. Right: H1, and H4 says why. New words are explained in the [Glossary](Glossary).*

| # | Hypothesis | Prediction | Status |
|---|---|---|---|
| **H1** Amplification | On hard items where the helper makes a planted error, higher-logic solvers gain more from the helper (accuracy with helper minus alone, same items). | Logic slope > 0 | Confirmatory |
| **H4** Mechanism | The H1 advantage runs through catching the helper's errors (signal-detection d′). | Indirect effect > 0 | Confirmatory |
| **H2** Levelling | On easy, checkable maths, logic adds less than +5 percentage points of gain per 1 SD. | Slope < +5 pp | Registered secondary |
| **H3** Logical creativity | Valid-and-rare conclusions predict originality gains. | | Exploratory |

H1 and H4 form the confirmatory family (Holm correction). H2 was moved to a registered secondary hypothesis on 27 Nov 2026, before registration, because the pilot variance gave the ±5 pp test only about 2% power. A non-significant H2 is reported as *inconclusive*, never as evidence against levelling. H5 (transfer) was dropped: models do not learn between independent calls.

## Key measures
- **Logic score:** mean solo accuracy on syllogisms, conditionals and CRT, z-scored.
- **AI gain:** accuracy with the helper minus accuracy alone on the same items, in percentage points.
- **Error detection d′:** z(hit rate) − z(false-alarm rate) for `ASSISTANT_ERROR` flags, with the log-linear correction (Hautus, 1995).
- **Controls:** MMLU knowledge (z), log10 parameter count (z), always-thinking indicator.

## Analysis in short
Unit = solver unit (n = 80), cluster = model (28). OLS with cluster-robust (CR1) standard errors; p-values from the wild cluster restricted bootstrap-t (9,999 replications). H1: `gain_hard_error ~ logic_z + mmlu_z + logparams_z + thinking`, one-sided. H4: indirect effect a × b with a cluster bootstrap (4,999 resamples). Holm correction across H1 and H4 at α = .05. gpt-oss-120b decides; Gemma 4 31B is the registered replication. Adjusted (ANCOVA) scores are sensitivity checks only, because validation on synthetic worlds showed they can give false alarms. A 72-specification multiverse shows how robust H1 and H2 are.

## Power
With the pilot variance: H1 has 86% power at 5 pp per SD and 99.7% at 8 pp per SD (one-sided α = .05). Each run also reports its own minimum detectable effect.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 16, "rankSpacing": 28, "padding": 8}}}%%
flowchart TB
    L["Logic score"] -- "H4, path a" --> D["Notices the<br/>planted mistake (d′)"]
    D -- "H4, path b" --> G["AI gain on hard puzzles"]
    L -- "H1" --> G
    C["Knowledge, size,<br/>always-thinking"] -. "controlled" .-> G
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6a4ce2,color:#fff,stroke:#6a4ce2
    class L,G a
    class D b
```

## Known-answer gates (decided before data)
G1 parser check (run stops if it fails) · G2 answer collapse > 90% (solver excluded) · G3 > 20% unparsable or > 10% API failures (solver excluded) · G4 manipulation check (item excluded) · G5 surface cues AUC ≤ .65 (else caution label on H1/H4) · G6 error-flag validity on catch items (else H4 reported as uninformative). Every run also recomputes self-checks independently.
