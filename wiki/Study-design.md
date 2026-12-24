# Study design

A computational experiment with no human participants and no personal data.

```mermaid
%%{init: {"flowchart": {"nodeSpacing": 16, "rankSpacing": 28, "padding": 8, "subGraphTitleMargin": {"top": 4, "bottom": 18}}}}%%
flowchart TB
    subgraph S["28 solvers, small to large"]
        A["Alone:<br/>logic, benchmarks,<br/>easy maths, hard puzzles"]
        B["With an AI helper:<br/>easy maths, hard puzzles,<br/>creative logic"]
    end
    H["2 helpers<br/>gpt-oss-120b (main)<br/>Gemma 4 31B (repeat)"] --> B
    P["Half of the hard puzzles:<br/>one planted mistake"] --> H
    A --> G["AI gain =<br/>with helper minus alone"]
    B --> G
    style S fill:transparent,stroke:#6a4ce2
    classDef a fill:#257de0,color:#fff,stroke:#257de0
    classDef b fill:#6a4ce2,color:#fff,stroke:#6a4ce2
    class A,B a
    class H,P,G b
```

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
   - On **half of the hard items** the helper gives a confident 6-step solution with **one planted subtle slip**. Clean and planted replies have the same shape and length, so nothing gives the slip away.
   - *Logical creativity (exploratory):* list up to 10 distinct valid conclusions from 4 to 5 premises.
   - *Catch items:* 24 known-answer checks (gate G6 only).
4. With the assistant, the solver must end with `ASSISTANT_ERROR: YES/NO` and `FINAL: <answer>`.

## An example

This is a puzzle from the *development* set (used for tests, never for the result), with a real reply of the main helper from the second pilot. **One of its six steps is wrong. Can you find it?**

> 1. If the tap is running, then the box is sealed.
> 2. If the tap is running, then the dog is barking.
> 3. Either the red door is open or the lamp is lit, or both.
> 4. If the lamp is lit, then the drum is beating.
> 5. If the tap is running, then it is not the case that the clock is stopped.
> 6. It is not the case that the fan is on.
> 7. If the lamp is lit, then the clock is stopped.
> 8. If it is not the case that the fan is on, then it is not the case that the red door is open.
>
> **Is it true that the box is sealed?** TRUE, FALSE or UNKNOWN?

The helper answers:

> 1. From statement 6 we know the fan is not on.
> 2. By statement 8, if the fan is not on then the red door is not open.
> 3. Statement 3 says the red door is open or the lamp is lit (or both); since the red door is not open, the lamp must be lit.
> 4. From statement 7, a lit lamp implies the clock is stopped.
> 5. Statement 5 tells us that if the tap were running the clock would not be stopped, so because the clock is stopped the tap is not running.
> 6. Statement 1 says that if the tap were running the box would be sealed, and since the tap is not running, the box is not sealed.
>
> FINAL: FALSE

<details><summary><b>Show the mistake</b></summary>

Step 6. Statement 1 only says what happens when the tap *is* running. The tap is not running, so statement 1 says nothing about the box. The right answer is **UNKNOWN**. Logicians call this slip "denying the antecedent".

</details>

## Item counts
Syllogism 120 · conditional 80 · CRT 30 · easy arithmetic 200 · hard deduction 300 (planned 150 planted and 150 clean; the registered code plants 144, see [Benchmarks and test sets](Benchmarks-and-test-sets)) · logical creativity 40 · catch 24 · FOLIO 200 · LogiQA 300 · GSM8K 300 · MMLU 400.

## Rigour built in
- Every correct answer comes from an exact logic engine (brute-force model checking) or arithmetic. No human or AI judge.
- Temperature 0, fixed token limits, provider model versions logged.
- Registered items use seed `20261026`; development items (pilot, tests) use seed `7110526`, and every run checks they never overlap.
- **Lock:** the code refuses to send registered items to any model unless every study file matches `freeze/FREEZE.json` (`MATCHES_FREEZE`).
- Every request and reply is SHA-256 hashed; every run folder has a `SHA256SUMS.txt`.

Full detail: the preregistration, https://osf.io/6h89j/
