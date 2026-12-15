# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""Write a SHARD copy of the frozen configs/study.yaml for filling the answer cache.

Scheduling only (deviation R1, see fullrun/DEVIATIONS_RUN.md): a shard runs the registered
'full' profile for a subset of solvers, so different machines (this cloud for the API models,
Kaggle GPUs for the Ollama models) can fill one shared answer cache. Nothing that reaches a
model changes: same items, seed, prompts, decoding, model ids. The confirmatory run itself is
then `python -m logicxai run --profile full` with the UNCHANGED configs/study.yaml over the
merged cache, so every answer is a cache hit.

usage: python fullrun/make_shard_config.py OUT.yaml [--solvers a,b,...] [--assistants-only]
"""
import argparse
from pathlib import Path

import yaml

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--solvers", default="")
ap.add_argument("--assistants-only", action="store_true")
a = ap.parse_args()
root = Path(__file__).resolve().parents[1]
cfg = yaml.safe_load((root / "configs" / "study.yaml").read_text(encoding="utf-8"))
full = cfg["profiles"]["full"]
known = {s["alias"] for s in cfg["solvers"]}
if a.assistants_only:
    full["solver_aliases"] = []
else:
    want = [x for x in a.solvers.split(",") if x]
    bad = set(want) - known
    if not want or bad:
        raise SystemExit(f"unknown or empty solvers: {sorted(bad) or want}")
    full["solver_aliases"] = want
full["analysis"] = False
Path(a.out).write_text(yaml.safe_dump(cfg, sort_keys=False, allow_unicode=True), encoding="utf-8")
print("wrote", a.out, "solvers:", full["solver_aliases"])
