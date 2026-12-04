# Study design

A computational experiment with no human participants and no personal data.

## Solvers
- 28 open-weight language models of very different sizes.
- Each runs in 3 reasoning modes: **direct** (answer only), **brief** (short reasoning), **careful** (step by step).
- Two "always-thinking" models (gpt-oss-20b, Gemma 4 26B) reason at length whatever the prompt says, so their three modes count as one unit.
- Total: 26 × 3 + 2 = **80 solver units**, clustered in 28 models.
- Small models (up to about 14B) run locally with Ollama; larger ones use free API tiers (Groq, Google AI Studio, Mistral). The route used is recorded for every call.

## Assistants (the AI helper)
- **gpt-oss-120b** on Groq (primary) and **Gemma 4 31B** on Google AI Studio (replication).

## What each solver does
1. **Logic battery, alone** (this gives the logic score): belief-bias syllogisms, conditional inferences (MP, MT, AC, DA), cognitive-reflection items with fresh numbers.
2. **Benchmarks, alone:** FOLIO and LogiQA (validity of the logic score), GSM8K (validity of the easy task), MMLU without logic/maths subjects (knowledge control).
3. **Tasks, alone and with each assistant:**
   - *Easy, checkable:* multi-step arithmetic word problems. The helper answers normally.
   - *Hard to verify:* rule-chain deduction puzzles at 4 levels (8, 12, 16, 20 statements; levels 3 and 4 need "either/or" case splits). Answer TRUE / FALSE / UNKNOWN.
   - On exactly **50% of hard items** the helper gives a confident 6-step solution with **one planted subtle slip**. Clean and planted replies have the same shape and length, so nothing gives the slip away.
   - *Logical creativity (exploratory):* list up to 10 distinct valid conclusions from 4 to 5 premises.
   - *Catch items:* 24 known-answer checks (gate G6 only).
4. With the assistant, the solver must end with `ASSISTANT_ERROR: YES/NO` and `FINAL: <answer>`.

## Item counts
Syllogism 120 · conditional 80 · CRT 30 · easy arithmetic 200 · hard deduction 300 (150 planted, 150 clean) · logical creativity 40 · catch 24 · FOLIO 200 · LogiQA 300 · GSM8K 300 · MMLU 400.

## Rigour built in
- Every correct answer comes from an exact logic engine (brute-force model checking) or arithmetic. No human or AI judge.
- Temperature 0, fixed token limits, provider model versions logged.
- Registered items use seed `20261026`; development items (pilot, tests) use seed `7110526`, and every run checks they never overlap.
- **Lock:** the code refuses to send registered items to any model unless every study file matches `freeze/FREEZE.json` (`MATCHES_FREEZE`).
- Every request and reply is SHA-256 hashed; every run folder has a `SHA256SUMS.txt`.

Full detail: the preregistration, https://osf.io/6h89j/
