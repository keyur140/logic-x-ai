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
- The cloud container runs the API models: Groq (gpt-oss-120b, gpt-oss-20b, allam-2-7b, qwen3.8-27b) and Google
  (Gemma 4 31B and 26B).
- Free Kaggle notebooks with 2 × NVIDIA T4 GPUs run the 22 Ollama models. They also run the two Mistral models
  through their registered Ollama fallback, because the Mistral API cannot be reached from the cloud container.

Each machine runs the registered `full` profile from a *shard* copy of `configs/study.yaml`
(`fullrun/make_shard_config.py`). A shard config only limits which solvers that machine runs and skips the analysis.
Everything a model sees stays the same:
- items, registered seed 20261026, prompts, decoding (temperature 0, top_p 1, seed), token limits and model ids
- the freeze must still be `MATCHES_FREEZE`, and the run refuses to start otherwise

**The confirmatory run itself** is `python -m logicxai run --profile full`, run with the unchanged frozen
`configs/study.yaml` over the merged cache, so every answer is a cache hit. Its manifest, together with every shard's
manifest and `logs/llm_calls.jsonl`, records which machine, provider, Ollama weight digest and GPU produced each answer.

**Why:** the author asked for the run to happen in the cloud. The cloud container has 4 CPU cores and no GPU, about
5 tokens per second for a 7B model, which would mean 2 to 3 months of running time. Kaggle's free GPUs are much faster
and cost nothing.

**Possible effect:** at temperature 0, Ollama on a GPU can give slightly different text than on a CPU, from
floating-point order. Any registered machine could produce the same small difference, and it does not favour any
hypothesis. The Ollama digests are recorded so the exact weights are known.
