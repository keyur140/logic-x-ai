# Decisions

**KEYUR SHAILESHKUMAR PATEL**, KP26 Research Lab (independent) · ORCID https://orcid.org/0009-0008-5261-043X<br>
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher<br>
*Conducted independently; not an official Brunel University London project.*

Every judgment call in this study is the author's. Each one was put to the author as a multiple-choice question with its
trade-offs and a recommended option, and the author chose. This page lists the choices in order, including the ones that
were later replaced. Codes such as D4 point to [`DEVIATIONS.md`](DEVIATIONS.md), where each change is explained. R1 is in
[`fullrun/DEVIATIONS_RUN.md`](fullrun/DEVIATIONS_RUN.md).

## Before registration

### 26 October 2026

| Question | The author's choice |
|---|---|
| 1. Who solves the puzzles, if no people take part? | About 20 open-weight AI models of very different sizes, each alone and with a stronger AI helper that sometimes makes a planted mistake. Not AI models that act as people |
| 2. How to reach the models | Free online services first, Ollama on a local computer as backup *(see also 13, 18, 20)* |
| 3. Which hypotheses carry the main test | H1 (amplification), H2 (levelling) and H4 (catching errors). H3 (logical creativity) is exploratory. H5 (transfer) is dropped *(see also 25)* |
| 4. Where the questions come from | Mostly new puzzles made by code from a seed, so no model can have seen them, plus public benchmarks. The author asked for a medium-sized benchmark set instead of a small one |
| 5. Which AI helpers | Llama 3.3 70B, and Qwen 2.5 72B to repeat the test *(replaced by 21)* |
| 6. How often the helper is wrong | On half of the hard puzzles, picked at random, so spotting errors can be told apart from distrusting everything |
| 7. Which effect is small enough to count as "none" for H2 | The stricter option: a standardised effect below .05 *(replaced by 9)* |
| 8. What else could explain the gain | Knowledge (MMLU questions) and model size are both controlled |
| 9. The strict H2 limit needs about 3,400 solvers | A limit of 5 percentage points of AI gain, and 28 models with 3 ways of thinking each (D1) |
| 10. The main outcome | Score with the AI, adjusted for the score alone *(reversed by 14)* |

### 5 November 2026

| Question | The author's choice |
|---|---|
| 11. How to keep test runs and the real study apart | Test runs use their own seed. The real questions stay locked until the plan is frozen (D2) |
| 12. What to do with a model that always gives the same answer | Leave it out when more than 90% of its answers in one set are the same. The rule was fixed before any data (D3) |
| 13. Where to run | Free online services plus Ollama, spread over many days. Cost: USD 0 |
| 14. The main outcome, after a test in made-up worlds where the truth is known | The plain gain: score with the AI minus score alone. The adjusted score gave 62 to 99% false alarms, so it is only a side check now (D4) |

### 20 November 2026

| Question | The author's choice |
|---|---|
| 15. In the pilot, strong models solved 90% or more of the hard puzzles | Add harder levels and keep the old puzzles (D6) |
| 16. A model writes "FINAL: Tanya earned $365". Is that a readable answer? | Yes. The answer is the last number on that line (D7) |
| 17. Some models always think at length, whatever the instruction says | Keep them, label them, and count their 3 ways of thinking as one solver (80 solvers in total) (D8) |

### 22 November 2026

| Question | The author's choice |
|---|---|
| 18. Free and slow, or a rented graphics card | Free only (D9) |

### 25 November 2026

| Question | The author's choice |
|---|---|
| 19. How to make puzzles harder | Longer chains, and "either/or" steps where both cases must be checked (D6) |
| 20. Where the small and the large models run | Small ones with Ollama, large ones on free online services (D10) |
| 21. New helpers, because Llama 3.3 70B was switched off | gpt-oss-120b (main) and Gemma 4 31B (to repeat the test) (D11) |

### 26 November 2026

| Question | The author's choice |
|---|---|
| 22. The 4 difficulty levels after the second pilot | Keep them as they are (D15) |
| 23. Wrong helper replies were shorter than right ones, which gives them away | One fixed shape for both: 6 numbered steps. A length of 450 to 800 characters was added, because the shape alone did not pass the check (D13) |
| 24. Gemma 4 26B often gets lost while thinking | Keep it, against the recommendation to replace it. The registered checks decide whether it counts (D14) |

### 27 November 2026

| Question | The author's choice |
|---|---|
| 25. With the spread seen in the pilot, H2 has only about 2% power | Test H2 as a registered *secondary* hypothesis. H1 and H4 carry the main test (D16) |

**27 November 2026: the plan was frozen and registered on OSF, DOI
[10.17605/OSF.IO/6H89J](https://doi.org/10.17605/OSF.IO/6H89J).**

## After registration

None of these changes a question, a prompt, a model setting or the analysis.

### 4 December 2026

| Question | The author's choice |
|---|---|
| 26. The licence of the code | AGPL-3.0-only (still open source), with a paid licence for closed products. The registered version stays MIT (D17) |

### 14 December 2026

| Question | The author's choice |
|---|---|
| 27. The largest local model does not fit on the free GitHub machines | Run it on a free Kaggle graphics card (R1) |

### 15 December 2026

| Question | The author's choice |
|---|---|
| 28. Groq cut its free limit to 100 requests a day: pay, swap, or wait? | Stay free, keep the registered models and services, and wait about 6 weeks (R1) |
| 29. Where the 22 small models and Mistral Nemo run | On free GitHub machines (the author's own idea), at most 6 jobs at a time to keep the load modest (R1) |

### 22 December 2026

| Question | The author's choice |
|---|---|
| 30. The second helper (Gemma 4 31B) failed the registered checks on most hard puzzles | Keep the registered plan: no third helper, and nothing is asked again. Decided before any score was looked at (R1) |

Known problems and their status are in [`ISSUES.md`](ISSUES.md).
