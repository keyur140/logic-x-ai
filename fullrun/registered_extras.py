# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""The registered analyses that the frozen code lacks or does in a slightly different way (fullrun/DEVIATIONS_RUN.md, R2).

    python fullrun/registered_extras.py RUN_DIR OUT_DIR

It reads a finished run and changes nothing in it. The statistics are the frozen functions, with the same settings and
random seeds as in the run; only the answers or the control variables differ. Two checks come first. From the raw
answers the script must get the run's own H1, H2, H4, S6, S7 and specification curve again, number by number. And
every new H1, H2 and H4 estimate must agree with fullrun/second_look.py, which doesn't use the study's code.
OUT_DIR gets extras.md (tables), extras.json (all numbers) and specification_curve/. Exit code 1 if a check fails.
"""
from __future__ import annotations

import json
import math
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from unittest.mock import patch

import pandas as pd

import second_look
from final_run import CFG, HELPERS, MADE_UP, in_registered_order  # also makes src/ importable
from logicxai import tables
from logicxai.analysis import CONFIRMATORY, _clean, _z, holm, mediation, regress
from logicxai.checks import COLLAPSE_SHARE, MAX_UNPARSED
from logicxai.multiverse import run_multiverse
from logicxai.report import author_lines

ST = CFG["study"]
SEED, REPS = int(ST["seed"]), int(ST["bootstrap_reps"])
ALPHA, BOUND = float(ST["alpha"]), float(ST["equivalence_bound_pp"])
THINKING = {s["alias"] for s in CFG["solvers"] if s.get("thinking")}
ROUTE = {s["alias"]: s.get("fallback_provider") or s["provider"] for s in CFG["solvers"]}   # used if answers are made up
MAIN, SECOND = HELPERS


# ------------------------------------------------------------- the frozen way
def units(rows: list[dict], out: set[str]) -> pd.DataFrame:
    """The frozen table of solver units made from these answers, without the units in `out`, with the frozen z-scores."""
    with tempfile.TemporaryDirectory() as d, patch.object(tables, "sorted", in_registered_order, create=True):
        sl = pd.read_csv(tables.build_tables(rows, CFG["solvers"], d, excluded=out)["solver_level"])
    sl = sl[~sl["excluded"].astype(bool)].reset_index(drop=True)
    for new, old in {"logic_z": "logic_score", "mmlu_z": "acc_mmlu", "logp_z": "log_params",
                     **{f"dprime_z__{h}": f"dprime__{h}" for h in HELPERS}}.items():
        sl[new] = _z(sl[old])
    return sl


def controls(sl: pd.DataFrame) -> list[str]:
    return ["mmlu_z", "logp_z"] + (["thinking"] if 0 < sl["thinking"].mean() < 1 else [])


def hypotheses(sl: pd.DataFrame, h: str, thinking_in_h2: bool = True) -> dict:
    """H1, H2 (with its lower bound for equivalence) and H4 with helper h, as in the frozen run_analysis."""
    seed, c = SEED + 100 * HELPERS.index(h), controls(sl)
    gain, easy = f"gain_hard_error__{h}", f"gain_easy_math__{h}"
    c2 = c if thinking_in_h2 else c[:2]

    def test(y, xs, null, side, k):
        return regress(sl, y, ["logic_z", *xs], test="logic_z", null=null, alternative=side, reps=REPS, seed=seed + k)

    return {"H1": test(gain, c, 0.0, "greater", 1), "H2": test(easy, c2, BOUND, "less", 2),
            "H2_lower": test(easy, c2, -BOUND, "greater", 3),
            "H4": mediation(sl, "logic_z", f"dprime_z__{h}", gain, c, "solver", reps=min(REPS, 4999), seed=seed + 4)}


def within(sl: pd.DataFrame, h: str) -> dict:
    """S6 and S7: does the mode with the better logic, inside the same model, also gain more?"""
    wm = sl.copy()
    for col in (f"gain_hard_error__{h}", f"gain_easy_math__{h}", "logic_z"):
        wm[col + "_wm"] = wm[col] - wm.groupby("solver")[col].transform("mean")
    return {"S6": regress(wm, f"gain_hard_error__{h}_wm", ["logic_z_wm"], test="logic_z_wm", alternative="greater",
                          reps=REPS, seed=SEED + 100 * HELPERS.index(h) + 10),
            "S7": regress(wm, f"gain_easy_math__{h}_wm", ["logic_z_wm"])}


def brief(r: dict) -> dict:
    """The numbers that are reported: estimate, 90% interval, one-sided p."""
    if "error" in r:
        return {"error": r["error"]}
    if "indirect" in r:
        return {"estimate": r["indirect"], "ci90": r["ci90_percentile"], "p": r["p_one_sided"], "n": r["n"]}
    name = r["x"][0]
    c = r["coef"][name]
    return {"estimate": c["b"], "se": c["se"], "ci90": c["ci"], "p": r.get("test", {}).get("p_wild_cluster"), "n": r["n"]}


# ----------------------------------------------------------------- new parts
def wider_gates(df: pd.DataFrame) -> dict[str, str]:
    """The registered gates in the two places where the frozen code doesn't look: G2 for MMLU, G3 for the creative lists."""
    hit = {}
    for unit, g in df.groupby("unit"):
        knowledge = g.loc[g["family"] == "mmlu", "pred"].dropna()
        same = knowledge.value_counts(normalize=True).max() if len(knowledge) else 0.0
        lists = g.loc[g["family"] == "logic_creative", "parsed"].astype(bool)
        unread = 1 - lists.mean() if len(lists) else 0.0
        why = []
        if same > COLLAPSE_SHARE:
            why.append(f"G2: {same:.0%} same answer in mmlu")
        if unread > MAX_UNPARSED:
            why.append(f"G3: {unread:.0%} unreadable lists in logic_creative")
        if why:
            hit[unit] = "; ".join(why)
    return hit


def by_level(df: pd.DataFrame, level: dict[str, int], sl: pd.DataFrame) -> dict:
    """AI gain and error detection for each of the four difficulty levels (means over solver units)."""
    hard = df[(df["family"] == "hard_deduction") & df["unit"].isin(sl["solver_unit"])].copy()
    hard["level"] = hard["item_id"].map(level)
    solo = hard[hard["condition"] == "alone"].groupby(["unit", "item_id"])["correct"].mean().rename("solo")
    out: dict = {}
    for h in HELPERS:
        a = hard[hard["assistant"] == h].join(solo, on=["unit", "item_id"]).dropna(subset=["solo"])
        a["gain"] = 100 * (a["correct"].astype(float) - a["solo"])
        a["flagged"] = 100.0 * (a["flag"] == True)   # noqa: E712
        out[h] = {}
        for lv in sorted(set(level.values())):
            wrong, right = (a[(a["level"] == lv) & (a["planted"] == p)] for p in (True, False))
            mean = lambda x, col: float(x.groupby("unit")[col].mean().mean()) if len(x) else None   # noqa: E731
            y = wrong.groupby("unit")["gain"].mean().rename("y")
            out[h][str(lv)] = {
                "puzzles_helper_wrong": int(wrong["item_id"].nunique()),
                "puzzles_helper_right": int(right["item_id"].nunique()),
                "alone_correct_pct": mean(a[a["level"] == lv].assign(pct=100 * a["solo"]), "pct"),
                "gain_helper_wrong_pp": mean(wrong, "gain"), "gain_helper_right_pp": mean(right, "gain"),
                "errors_flagged_pct": mean(wrong, "flagged"), "false_alarms_pct": mean(right, "flagged"),
                "logic_slope_helper_wrong": brief(regress(sl.join(y, on="solver_unit"), "y", ["logic_z", *controls(sl)]))}
    return out


def by_group(sl: pd.DataFrame, col: str) -> dict:
    shown = {"gain_hard_helper_wrong": "gain_hard_error", "gain_easy": "gain_easy_math", "detection_dprime": "dprime"}
    return {str(name): {"units": len(g), "models": int(g["solver"].nunique()), "logic_score": g["logic_score"].mean(),
                        **{f"{k}__{h}": g[f"{c}__{h}"].mean() for h in HELPERS for k, c in shown.items()}}
            for name, g in sl.groupby(col)}


def belief_bias(sl: pd.DataFrame) -> dict:
    """Accuracy on syllogisms that conflict with everyday belief, minus accuracy on those that fit it (without neutral ones)."""
    b = sl["belief_bias_index"]
    others = ["logic_score", *(f"{k}__{h}" for h in HELPERS for k in ("gain_hard_error", "dprime"))]
    return {"mean_index": b.mean(), "sd": b.std(), "units_below_zero": int((b < 0).sum()), "units": int(b.notna().sum()),
            "spearman": {c: sl[["belief_bias_index", c]].corr(method="spearman").iloc[0, 1] for c in others}}


def decisions(v: dict) -> dict[str, bool]:
    """Supported or not, by the registered rule: Holm over H1 and H4, H2 on its own p-value."""
    p = {h: v[h].get("p", 1.0) for h in ("H1", "H2", "H4")}
    return {h: x < ALPHA for h, x in {**holm({h: p[h] for h in CONFIRMATORY}), "H2": p["H2"]}.items()}


def words(run: dict, models_left: int, planted: dict[str, int], variants: dict) -> dict:
    """The result of each hypothesis in the words fixed in 1.3, 5.2, 5.4 and 5.7 of the preregistration."""
    said, main_rule = {}, decisions(variants[MAIN]["in the run"])
    for h in ("H1", "H2", "H4"):
        c = run["confirmatory"][h]
        x = brief(run["by_assistant"][MAIN][h])
        if h == "H2":
            word = "supported (logic adds less than 5 points)" if c["supported"] else "inconclusive"
            if c.get("equivalent_within_bound"):
                word += ", equivalent to zero"
            if "ci90" in x and x["ci90"][1] < 0:
                word += ", levelling (the whole 90% interval is below 0)"
        else:
            word = "supported" if c["supported"] else "not supported"
        notes = list(c.get("labels", []))
        notes += [f"another answer in the version \"{k}\"" for k, v in variants[MAIN].items()
                  if decisions(v)[h] != main_rule[h]]
        if not c.get("interpretable", True):
            word = "UNINFORMATIVE"
        r = brief(run["by_assistant"][SECOND][h])
        again = "error" not in r and "error" not in x and r["estimate"] * x["estimate"] > 0 and r["p"] < ALPHA
        said[h] = {"result": word, "notes": notes, "p": c["p_raw"], "p_holm": c["p_holm"], **x,
                   "replication": "replicates" if again else "does not replicate", "replication_numbers": r}
    gates = run["gates"]
    weak = [f"only {planted[SECOND]} planted puzzles with a usable reply (the main helper has {planted[MAIN]})"]
    weak += ["planted replies differ in surface features (G5)"] * (gates.get("G5", {}).get(SECOND, {}).get("pass") is False)
    weak += ["the error-flag check failed (G6)"] * (not gates["G6"][SECOND].get("pass"))
    return {"hypotheses": said, "models_left": models_left, "underpowered": models_left < 20,
            "notes_on_the_replication": weak, "smallest_H1_effect_with_80_percent_power": run.get("mde_H1_pp_per_sd")}


# ------------------------------------------------------------------- report
def num(x, nd: int = 2, unit: str = "") -> str:
    return "n/a" if x is None or math.isnan(x) else f"{x:.{nd}f}{unit}"


def prob(name: str, p: float) -> str:
    return f"{name} < .001" if p < 0.001 else f"{name} = {p:.3f}"


def cell(x: dict) -> str:
    """estimate [90% interval], p"""
    if "error" in x:
        return x["error"]
    p = "" if x.get("p") is None else ", " + prob("p", x["p"])
    return f"{x['estimate']:+.2f} [{x['ci90'][0]:+.2f}, {x['ci90'][1]:+.2f}]{p}"


def table(head: list[str], rows: list[list]) -> list[str]:
    line = lambda cells: "| " + " | ".join(map(str, cells)) + " |"   # noqa: E731
    return [line(head), "|" + "---|" * len(head), *map(line, rows), ""]


def write(e: dict, out: Path) -> None:
    w, curve, bias = e["registered_words"], e["specification_curve"], e["belief_bias"]

    def result(x: dict) -> str:
        holm_p = ", " + prob("Holm p", x["p_holm"]) if x["p_holm"] is not None else ""
        return f"**{x['result']}**: {cell(x)}{holm_p}" + "".join(f"; {n}" for n in x["notes"])

    text = ["# Logic × AI: the registered analyses that the frozen code lacks", "", *(f"{x}  " for x in author_lines()), ""]
    if e["made_up_answers"]:
        text += ["> **TEST with made-up answers. These numbers say nothing about real models.**", ""]
    text += [f"Run `{e['run_id']}`. Why this file exists: deviation R2 in `fullrun/DEVIATIONS_RUN.md`. Effects are in percentage "
             "points of AI gain per 1 SD of logic score, with 90% intervals and one-sided p-values. H4 is the indirect effect "
             "through error detection. \"In the run\" is what the frozen code reports.", "",
             "## The results in the registered words", "",
             *table(["", f"Main helper ({MAIN}) decides", f"Second helper ({SECOND})"],
                    [[h, result(x), f"{x['replication']}: {cell(x['replication_numbers'])}"]
                     for h, x in w["hypotheses"].items()]),
             f"{w['models_left']} models are left after the exclusion gates"
             + (": **underpowered**, fewer than 20." if w["underpowered"] else ".")
             + " The smallest H1 effect that this run finds with 80% power: "
             f"{num(w['smallest_H1_effect_with_80_percent_power'], 1)} points. "
             f"About the second helper: {'; '.join(w['notes_on_the_replication'])}.", "",
             "## Both versions, where text and code differ", ""]
    for h in HELPERS:
        h2, inside = e["variants"][h], e["within_model"][h]
        text += [f"**{h}**", "", *table(["", "In the run", "As written in the preregistration"], [
            ["H2", cell(h2["in the run"]["H2"]), cell(h2["H2 without the thinking control"]["H2"])],
            *([f"{x}, inside one model, {task}", *(cell(inside[k][x]) for k in ("in the run", "without the thinking models"))]
              for x, task in (("S6", "hard puzzles"), ("S7", "easy tasks")))])]
    text += [*table(["Specification curve", "In the run", "With the thinking models"], [
        [f"{h}: share that agrees", *(f"{curve[k][h]['share_supporting']:.0%}" for k in ("in the run", "with the thinking models"))]
        for h in ("H1", "H2")]), "## Sensitivity: does the result depend on this choice?", ""]
    for h in HELPERS:
        text += [f"**{h}**", "", *table(["", "H1", "H2", "H4"], [
            [k, *(cell(e["variants"][h][k][x]) for x in ("H1", "H2", "H4"))]
            for k in ("in the run", "without unreadable answers", "with the gates on every task family")])]
    more = [f"{u} ({why})" for u, why in e["wider_gates"].items()]
    text += [f"Unreadable answers left out: {e['unreadable_answers']:,} of {e['answers']:,}. The gates on every task family leave "
             f"out {len(more) or 'no'} more solver units{': ' if more else ''}{'; '.join(more)}.", "",
             "## Exploratory: by difficulty of the hard puzzles", ""]
    for h in HELPERS:
        text += [f"**{h}** (in brackets: the number of puzzles with a usable reply)", "", *table(
            ["Level", "Right alone", "Gain, helper wrong", "Gain, helper right", "Errors flagged", "False alarms",
             "Slope of logic, helper wrong"],
            [[lv, num(x["alone_correct_pct"], 1, "%"), f"{num(x['gain_helper_wrong_pp'], 1)} ({x['puzzles_helper_wrong']})",
              f"{num(x['gain_helper_right_pp'], 1)} ({x['puzzles_helper_right']})", num(x["errors_flagged_pct"], 1, "%"),
              num(x["false_alarms_pct"], 1, "%"), cell(x["logic_slope_helper_wrong"])] for lv, x in e["by_level"][h].items()])]
    for name, title in (("mode", "reasoning mode"), ("route", "where the model ran"), ("model_family", "model family")):
        text += [f"## Exploratory: by {title}", "", *table(
            ["", "Units", "Logic score", "Gain, helper wrong", "Gain, easy", "Detection d′"],
            [[k, x["units"], num(x["logic_score"]), num(x[f"gain_hard_helper_wrong__{MAIN}"], 1), num(x[f"gain_easy__{MAIN}"], 1),
              num(x[f"detection_dprime__{MAIN}"])] for k, x in e["by_group"][name].items()]),
            f"With {MAIN}. The numbers for {SECOND} are in extras.json.", ""]
    rank = bias["spearman"]
    text += ["## Exploratory: belief bias", "",
             "Accuracy on syllogisms that conflict with everyday belief, minus accuracy on those that fit it: "
             f"{num(100 * bias['mean_index'], 1)} points on average (SD {num(100 * bias['sd'], 1)}), below zero in "
             f"{bias['units_below_zero']} of {bias['units']} solver units. Rank correlation of this difference with the logic score "
             f"{num(rank['logic_score'])}, with the gain when {MAIN} is wrong {num(rank[f'gain_hard_error__{MAIN}'])}, "
             f"with error detection {num(rank[f'dprime__{MAIN}'])}.", "",
             "## Checks of this script", "", *(f"- {'ok' if good else '**FAIL**'}: {name}" for name, good in e["checks"].items()), ""]
    (out / "extras.md").write_text("\n".join(text), encoding="utf-8")
    (out / "extras.json").write_text(json.dumps(_clean(e), indent=1) + "\n", encoding="utf-8")


def main(run: Path, out: Path) -> bool:
    out.mkdir(parents=True, exist_ok=True)
    result = json.loads((run / "analysis" / "results.json").read_text(encoding="utf-8"))
    manifest = json.loads((run / "manifest.json").read_text(encoding="utf-8"))
    rows = [{**t, "mode": "pooled"} if t["solver"] in THINKING else t for t in second_look.answers(run)]
    gone = second_look.left_out(run)
    readable = [t for t in rows if t["status"] != "ok" or t["parsed"]]
    df = pd.DataFrame([{k: v for k, v in t.items() if k not in ("text", "creative")} for t in rows if t["status"] == "ok"])
    df["unit"] = df["solver"] + "|" + df["mode"]
    wider = {u: why for u, why in wider_gates(df).items() if u not in gone}

    sl = units(rows, gone)
    data = {"in the run": (sl, True), "H2 without the thinking control": (sl, False),
            "without unreadable answers": (units(readable, gone), True)}
    if wider:
        data["with the gates on every task family"] = (units(rows, gone | set(wider)), True)
    with ProcessPoolExecutor() as pool:
        jobs = {(h, name): pool.submit(hypotheses, d, h, thinking) for h in HELPERS for name, (d, thinking) in data.items()}
        full = {k: j.result() for k, j in jobs.items()}
    variants = {h: {name: {x: brief(r) for x, r in full[h, name].items()} for name in data} for h in HELPERS}
    for h in HELPERS:
        for r in variants[h].values():
            if "error" not in r["H2"]:
                r["H2"]["equivalent_to_zero"] = max(r["H2"]["p"], r["H2_lower"]["p"]) < ALPHA
        variants[h].setdefault("with the gates on every task family", variants[h]["in the run"])

    models = sl[sl["mode"] != "pooled"]
    inside = {h: {"in the run": within(sl, h), "without the thinking models": within(models, h)} for h in HELPERS}
    analysed, curve = pd.read_csv(run / "analysis" / "solver_level_analysed.csv"), {}
    for name, change in {"in the run": {}, "with the thinking models": {"pooled": "careful"}}.items():
        folder = out / "specification_curve" / name.replace(" ", "_")   # "careful" is in both of its sets of modes
        folder.mkdir(parents=True, exist_ok=True)
        curve[name] = run_multiverse(analysed.replace({"mode": change}), HELPERS, BOUND, ALPHA, folder, "gain")

    with open(run / "items" / "hard_deduction.jsonl", encoding="utf-8") as f:
        level = {i["item_id"]: int(i["meta"].get("level", 1)) for i in map(json.loads, f)}
    made_up = bool((df["route_provider"] == MADE_UP).any())
    route = ROUTE if made_up else df.groupby("solver")["route_provider"].first()
    sl["route"] = sl["solver"].map(route).map(lambda p: "local (Ollama)" if p == "ollama" else "API")
    puzzles = df[(df["family"] == "hard_deduction") & df["planted"].astype(bool)]
    planted = {h: int(puzzles.loc[puzzles["assistant"] == h, "item_id"].nunique()) for h in HELPERS}

    # ---- checks
    def close(a, b) -> bool:
        """The same numbers, up to rounding in the last digits."""
        if isinstance(a, dict):
            return a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
        if isinstance(a, list):
            return len(a) == len(b) and all(map(close, a, b))
        return abs(a - b) < 1e-9 if isinstance(a, (int, float)) else a == b

    def same(a: dict, b: dict) -> bool:
        return close(brief(a), brief(b))

    def agrees(rows_, out_, name: str) -> bool:
        mine = second_look.estimates(rows_, out_)
        return all(abs(variants[h][name][x]["estimate"] - mine[h][x]) < 1e-6 for h in HELPERS for x in ("H1", "H2", "H4"))

    by, plain, as_written = result["by_assistant"], second_look.estimates(rows, gone), "H2 without the thinking control"
    checks = {
        "H1, H2 and H4 of the run come out again, from the raw answers":
            all(same(full[h, "in the run"][x], by[h][x]) for h in HELPERS for x in ("H1", "H2", "H4")),
        "S6 and S7 of the run come out again":
            all(same(inside[h]["in the run"][x], by[h][y]) for h in HELPERS
                for x, y in (("S6", "S6_within_model_hard_error"), ("S7", "S7_within_model_easy"))),
        "the specification curve of the run comes out again": close(curve["in the run"], result["multiverse"]),
        f"a second calculation agrees: {as_written}":
            all(abs(variants[h][as_written]["H2"]["estimate"] - plain[h]["H2_as_written"]) < 1e-6 for h in HELPERS),
        "a second calculation agrees: without unreadable answers": agrees(readable, gone, "without unreadable answers"),
        "a second calculation agrees: with the gates on every task family":
            agrees(rows, gone | set(wider), "with the gates on every task family"),
        "the levels 1 to 4 have the same number of hard puzzles":
            sorted(level.values()) == sorted([1, 2, 3, 4] * (len(level) // 4)),
    }
    e = {"run_id": manifest["run_id"], "made_up_answers": made_up, "answers": len(df),
         "unreadable_answers": len(rows) - len(readable),
         "registered_words": words(result, int(sl["solver"].nunique()), planted, variants), "variants": variants,
         "within_model": {h: {k: {x: brief(r) for x, r in v.items()} for k, v in inside[h].items()} for h in HELPERS},
         "specification_curve": curve, "wider_gates": wider, "by_level": by_level(df, level, sl),
         "by_group": {c: by_group(sl, c) for c in ("mode", "route", "model_family")}, "belief_bias": belief_bias(sl),
         "checks": checks}
    write(e, out)
    print("\n".join(("ok    " if good else "FAIL  ") + name for name, good in checks.items()))
    return all(checks.values())


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    raise SystemExit(0 if main(Path(sys.argv[1]), Path(sys.argv[2])) else 1)
