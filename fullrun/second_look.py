# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""A second look at a finished run: the main numbers once more, from the raw answers, without the study's own code.

    python fullrun/second_look.py RUN_DIR

It reads raw/trials.jsonl, the list of excluded solver units and configs/study.yaml, follows sections 4.3, 5.1 and 5.2
of the preregistration, and compares its estimates for H1, H2 and H4 with analysis/results.json, for both helpers. It
also checks that the study's code followed the registered plan: which helper decides the hypotheses, which variables
are in the model, which tests are in the Holm family, how many bootstrap samples were drawn. Exit code 1 if anything
differs. It uses nothing from src/logicxai, so a mistake there can't hide here.
"""
import collections
import csv
import json
import math
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import yaml

STUDY = yaml.safe_load((Path(__file__).resolve().parents[1] / "configs" / "study.yaml").read_text(encoding="utf-8"))
PRIMARY, REPLICATION = (a["alias"] for a in STUDY["assistants"])   # registered: gpt-oss-120b, Gemma 4 31B
MODEL = {s["alias"]: s for s in STUDY["solvers"]}


def mean(xs):
    return sum(xs) / len(xs) if len(xs) else math.nan


def z(xs):
    a = np.array(xs, dtype=float)   # a missing value stays missing
    sd = np.nanstd(a)
    return (a - np.nanmean(a)) / sd if sd else a * 0


def slopes(y, *xs):
    """Ordinary least squares with an intercept, on the complete rows; returns the slope of every x."""
    d = np.column_stack([y, np.ones(len(y)), *xs])
    d = d[~np.isnan(d).any(axis=1)]
    return np.linalg.lstsq(d[:, 1:], d[:, 0], rcond=None)[0][1:]


def answers(run: Path):
    with open(run / "raw" / "trials.jsonl", encoding="utf-8") as f:
        yield from map(json.loads, f)


def left_out(run: Path) -> set:
    with open(run / "scored" / "exclusions.csv", encoding="utf-8") as f:
        return {r["solver_unit"] for r in csv.DictReader(f) if r["excluded"] == "True"}


def estimates(trials, out: set) -> dict:
    """H1, H2 and H4 for both helpers from these answers, without the solver units in `out`."""
    alone = collections.defaultdict(lambda: collections.defaultdict(list))    # (unit, family) -> item -> right or wrong
    helped = collections.defaultdict(list)                                    # (unit, family, helper) -> answers
    knowledge = collections.defaultdict(list)                                 # model -> right or wrong (MMLU)
    for t in trials:
        if t["status"] != "ok":
            continue
        unit = (t["solver"], "pooled" if MODEL[t["solver"]].get("thinking") else t["mode"])
        if t["family"] == "mmlu":
            knowledge[t["solver"]].append(t["correct"])
        elif t["condition"] == "alone":
            alone[unit, t["family"]][t["item_id"]].append(t["correct"])
        else:
            helped[unit, t["family"], t["assistant"]].append(t)
    units = sorted({u for u, _ in alone if "|".join(u) not in out})
    share = lambda unit, family: mean([c for cs in alone[unit, family].values() for c in cs])   # noqa: E731
    logic = z([mean([share(u, f) for f in ("syllogism", "conditional", "crt")]) for u in units])
    controls = [z([mean(knowledge[m]) for m, _ in units]), z([math.log10(MODEL[m]["params_b"]) for m, _ in units])]
    thinking = [float(bool(MODEL[m].get("thinking"))) for m, _ in units]
    if 0 < mean(thinking) < 1:   # registered: a control while both kinds of model are in the analysis
        controls.append(thinking)

    def gain(unit, family, trials):
        """Percentage points: right with the helper minus right alone, on the questions answered both ways."""
        solo = alone[unit, family]
        both = {t["item_id"] for t in trials} & solo.keys()
        return 100 * (mean([t["correct"] for t in trials if t["item_id"] in both]) - mean([c for i in both for c in solo[i]]))

    def dprime(trials):
        """Error detection: z(hit rate) - z(false-alarm rate), log-linear correction (Hautus, 1995)."""
        rate = lambda flags: (sum(flags) + 0.5) / (len(flags) + 1)   # noqa: E731
        wrong, right = ([t["flag"] is True for t in trials if t["assistant_error_present"] == e] for e in (1, 0))
        return NormalDist().inv_cdf(rate(wrong)) - NormalDist().inv_cdf(rate(right)) if wrong and right else math.nan

    found = {"units": len(units)}
    for h in (PRIMARY, REPLICATION):
        hard = {u: helped[u, "hard_deduction", h] for u in units}
        error_gain = [gain(u, "hard_deduction", [t for t in hard[u] if t["planted"]]) for u in units]
        easy_gain = [gain(u, "easy_math", helped[u, "easy_math", h]) for u in units]
        catch = z([dprime(hard[u]) for u in units])
        a = slopes(catch + 0 * np.array(error_gain), logic, *controls)[0]   # both paths on the units that have both values
        b = slopes(error_gain, catch, logic, *controls)[0]
        found[h] = {"H1": slopes(error_gain, logic, *controls)[0], "H2": slopes(easy_gain, logic, *controls)[0], "H4": a * b,
                    "H2_as_written": slopes(easy_gain, logic, *controls[:2])[0]}   # 5.1 names no thinking control for H2
    return found


def compare(run: Path) -> bool:
    r = json.loads((run / "analysis" / "results.json").read_text(encoding="utf-8"))
    mine, ok = estimates(answers(run), left_out(run)), True

    def say(good, text):
        nonlocal ok
        ok &= bool(good)
        print(("ok    " if good else "FAIL  ") + text)

    main_model = r["by_assistant"][PRIMARY]
    say(r["primary_assistant"] == PRIMARY and r["replication"]["assistant"] == REPLICATION,
        f"the hypotheses are decided with {PRIMARY}, {REPLICATION} is the replication "
        f"(the run used {r['primary_assistant']} and {r['replication']['assistant']})")
    say(r["n_solver_units_total"] == 80 and r["n_solvers"] == mine["units"],
        f"solver units: {r['n_solver_units_total']} in all, {r['n_solvers']} after the exclusion gates")
    say(r["holm_family"] == ["H1", "H4"] and r["alpha"] == 0.05 and r["equivalence_bound_pp"] == 5
        and r["primary_outcome"] == "gain", "Holm family H1 and H4, alpha .05, H2 bound 5 points, outcome = gain")
    say(all(main_model[h]["x"][:3] == ["logic_z", "mmlu_z", "logp_z"] and main_model[h]["x"][3:] in ([], ["thinking"])
            for h in ("H1", "H2")), "controls: knowledge, model size and thinking")
    say((main_model["H1"]["test"]["null"], main_model["H1"]["test"]["alternative"]) == (0, "greater")
        and (main_model["H2"]["test"]["null"], main_model["H2"]["test"]["alternative"]) == (5, "less")
        and main_model["H1"]["test"]["reps"] == main_model["H2"]["test"]["reps"] == 9999
        and 4900 <= main_model["H4"]["reps"] <= 4999, "test directions, 9,999 and 4,999 bootstrap samples")
    say(all(r["multiverse"][h]["n_specifications"] == 72 for h in ("H1", "H2")), "72 specifications per hypothesis")
    for h in (PRIMARY, REPLICATION):
        x = r["by_assistant"][h]
        code = {"H1": x["H1"]["coef"]["logic_z"]["b"], "H2": x["H2"]["coef"]["logic_z"]["b"], "H4": x["H4"]["indirect"]}
        for name, value in code.items():
            say(abs(value - mine[h][name]) < 1e-6, f"{name} with {h}: study code {value:+.4f}, second look {mine[h][name]:+.4f}")
        if h == PRIMARY:
            shown = {k: v.get("estimate_pp_per_sd", v.get("indirect")) for k, v in r["confirmatory"].items()}
            say(all(abs(shown[k] - mine[h][k]) < 1e-6 for k in code), "the results table shows these numbers")
    return ok


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    raise SystemExit(0 if compare(Path(sys.argv[1])) else 1)
