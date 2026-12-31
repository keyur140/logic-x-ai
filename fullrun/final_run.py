# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""Everything around the one confirmatory run (deviation R1). Used by .github/workflows/final-run.yml.

  python fullrun/final_run.py collect DIR [--final]        put every saved answer into DIR; stop if two copies disagree
  python fullrun/final_run.py questions                    load the four public question sets (up to three tries)
  python fullrun/final_run.py check DIR OUT.json [--final | --finished LIST]
                                                           is every answer there that the study needs? Never a score.
  python fullrun/final_run.py weights ZIPS OUT.json        which Ollama and which exact weights answered in every turn
  python fullrun/final_run.py same-weights OUT.json        does the Ollama on this machine have those same weights?
  python fullrun/final_run.py run DIR RUNS RUN_ID          the registered run over the answers in DIR
  python fullrun/final_run.py after RUN_DIR OUT.json       after the run: complete, as registered, every number right?
  python fullrun/final_run.py strip RUN_DIR                before publishing: take the four public question sets out
  python fullrun/final_run.py fill RUN_DIR                 load them again and check them against the run's SHA-256
  python fullrun/final_run.py pretend DIR NEW              rehearsal only: NEW = the helper replies of DIR and one
                                                           made-up answer for every question to every model

run is the registered command, python -m logicxai run --profile full, with the frozen code and the frozen
configs/study.yaml. One thing is put right from outside: the frozen code sorts the two helper AIs by name and takes
the first one as the primary helper. Registered is the first one of the config, gpt-oss-120b (fullrun/DEVIATIONS_RUN.md, R2).
check lets the same frozen code walk through the whole study, so the list of needed answers can't differ from the
real one. It reads saved answers only, asks no model, and stops before anything is scored.
strip is there because FOLIO, LogiQA, GSM8K and MMLU keep their own licences (NOTICE.md): their text is not published
with a run. The SHA-256 of the four files stays in the run's manifest.json, so fill can prove that they are the same.
"""
from __future__ import annotations

import collections
import io
import json
import os
import re
import sys
import tarfile
import tempfile
import threading
import time
import urllib.error
import zipfile
from pathlib import Path
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "tools"), str(ROOT / "fullrun")]
from logicxai import llm, mock, runner, tables  # noqa: E402
from logicxai.provenance import (canonical_json, sha256_bytes, sha256_file, sha256_text, utc_now,  # noqa: E402
                                 verify_sha256sums)

CONFIG = ROOT / "configs" / "study.yaml"
CFG = yaml.safe_load(CONFIG.read_text(encoding="utf-8"))
FULL = CFG["profiles"]["full"]
SETS = {**FULL["items"], **FULL["benchmarks"]}
HELPERS = [a["alias"] for a in CFG["assistants"]]
SOLVERS = [s["alias"] for s in CFG["solvers"]]
TAG = {s["alias"]: s["model_id"] if s["provider"] == "ollama" else s.get("fallback_model_id") for s in CFG["solvers"]}
SEEDS = sorted((ROOT / "fullrun" / "seed" / "runs").glob("*__*.tgz"))       # the model that ran on the Kaggle GPU
KAGGLE = {t.name.split("__")[0] for t in SEEDS}
# Answers that Ollama stopped on all 6 registered tries (fullrun/DEVIATIONS_RUN.md, R1 update of 22 Dec 2026). The final
# run asks for them once more. No other answer may be missing.
CUT_OFF = {"smollm2-360m": 9, "gemma2-2b": 2}
# From the manifest of its last Kaggle session (19 Dec 2026). The run logs of the other local models are on GitHub.
KAGGLE_WEIGHTS = {"mistral-small-24b": "8039dd90c1138d772437a0779a33b7349efd5d9cca71edcd26e4dd463f90439d"}
KAGGLE_OLLAMA = "not logged, the newest one on 15 and 19 Dec 2026"
MADE_UP = "made-up"
ANSWER = re.compile(r"(?:\./)?([0-9a-f]{2}/[0-9a-f]{64}\.json)")


def saved_answers_only() -> None:
    """No key and no way out to the internet; only an Ollama on this machine can be asked. The placeholders let the
    saved answers of Groq and Google be read. Without a Mistral key both Mistral models read the answers of their
    registered Ollama fallback."""
    for provider in llm.PROVIDERS.values():
        for name in provider["key_envs"]:
            os.environ.pop(name, None)
    nowhere = "http://127.0.0.1:9"
    os.environ.update(GROQ_API_KEY="cache-only", GOOGLE_API_KEY="cache-only", HTTPS_PROXY=nowhere, HTTP_PROXY=nowhere,
                      https_proxy=nowhere, http_proxy=nowhere, NO_PROXY="127.0.0.1,localhost",
                      no_proxy="127.0.0.1,localhost", HF_HUB_OFFLINE="1", HF_DATASETS_OFFLINE="1")


# ------------------------------------------------------------------ collect
def answers_in(tgz: bytes) -> dict[str, bytes]:
    """{file name: content} of the saved answers in one cache.tgz (notes such as _budget_state.json are left out)."""
    with tarfile.open(fileobj=io.BytesIO(tgz), mode="r:*") as tf:
        return {m[1]: tf.extractfile(t).read() for t in tf if t.isfile() and (m := ANSWER.fullmatch(t.name))}


def add(into: Path, part: str, answers: dict[str, bytes]) -> None:
    """Adds the answers of one part. An answer that is there already must be the same, byte by byte."""
    new, other = 0, []
    for name, content in answers.items():
        f = into / name
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(content)
            new += 1
        elif f.read_bytes() != content:
            other.append(name)
    print(f"{part}: {len(answers):,} files, {new:,} new", flush=True)
    if other:
        sys.exit(f"STOP: {len(other)} answers of {part} differ from another part's copy, for example {other[0]}")


def collect(into: Path, final: bool) -> None:
    import gh_cache
    done = {a["name"].removeprefix("done-") for a in gh_cache._starting_with("done-")}
    parts = ["assist-" + a for a in HELPERS] + ["api-solvers"] + [
        s["alias"] for s in CFG["solvers"] if "ollama" in (s["provider"], s.get("fallback_provider"))
        and s["alias"] not in KAGGLE]
    still = [p for p in parts if p not in done]
    print("not finished yet:", ", ".join(still) or "none")
    if final and still:
        sys.exit("STOP: the final run needs every part to be finished")
    for part in ["api"] + parts:
        answers: dict[str, bytes] = {}
        for k, copy in enumerate(gh_cache._all("cache-" + part)):   # newest first; an older copy only adds (15 Dec 2026)
            try:
                z = zipfile.ZipFile(io.BytesIO(gh_cache._get(copy["archive_download_url"])))
            except urllib.error.HTTPError as e:
                if final or e.code not in (404, 410):
                    raise
                print(f"{part}: copy {k} was replaced meanwhile by a running job")
                continue
            older = {n: c for f in z.namelist() if f.endswith(".tgz") for n, c in answers_in(z.read(f)).items()}
            if differ := sum(answers.get(n, c) != c for n, c in older.items()):
                print(f"{part}: {differ} answers of older copy {k} differ; the newest copy counts")
            answers = {**older, **answers}
        if not answers:
            sys.exit(f"STOP: no saved answers of {part}")
        add(into, part, answers)
    for t in SEEDS:
        add(into, t.name, answers_in(t.read_bytes()))


# ---------------------------------------------------------------- questions
def questions() -> dict[str, list]:
    from logicxai.benchmarks import load_benchmark
    for wait in (0, 150, 300):   # Hugging Face sometimes refuses a shared machine for a while
        time.sleep(wait)
        loaded = {}
        for name, n in FULL["benchmarks"].items():
            try:
                loaded[name] = load_benchmark(name, n, int(CFG["study"]["seed"]), CFG["benchmark_revisions"][name])
                print("question set", name, len(loaded[name]), flush=True)
            except Exception as e:
                print("question set", name, f"not loaded: {type(e).__name__} {str(e)[:160]}", flush=True)
        if {name: len(rows) for name, rows in loaded.items()} == FULL["benchmarks"]:
            return loaded
    sys.exit("STOP: a public question set could not be loaded")


def strip(run: Path) -> None:
    for name in FULL["benchmarks"]:
        (run / "items" / f"{name}.jsonl").unlink(missing_ok=True)
    (run / "items" / "PUBLIC_QUESTION_SETS.txt").write_text(
        f"Four files are left out here: {', '.join(f'{name}.jsonl' for name in FULL['benchmarks'])}.\n"
        "They hold the text of public question sets, which keep their own licences.\n\n"
        "To make them again, in a copy of https://github.com/keyur140/logic-x-ai:\n"
        "  python fullrun/final_run.py fill <folder of this run>\n"
        "This loads the same questions at the same pinned revisions from Hugging Face, and checks the four files\n"
        "against the SHA-256 in manifest.json.\n", encoding="utf-8")


def fill(run: Path) -> None:
    known = json.loads((run / "manifest.json").read_text(encoding="utf-8"))["stages"]["items"]["sha256"]
    other = []
    for name, rows in questions().items():
        path = run / "items" / f"{name}.jsonl"
        runner._write_jsonl(path, [q.to_dict() for q in rows])   # as the study writes them
        if sha256_file(path) != known[name]:
            other.append(name)
    if other:
        sys.exit(f"STOP: not the questions of this run: {', '.join(other)}")
    print("the four files are back, and their SHA-256 is that of the run")


# -------------------------------------------------------------------- check
class Stop(Exception):
    """Raised where the study would start to score."""


def walk(cache: Path, make_up: bool = False) -> dict:
    """The registered study, run by its own frozen code up to the last answer, on saved answers only. No model is
    asked: a request without a saved answer is noted (or, for the rehearsal, gets a made-up one)."""
    asked: dict[str, str] = {}
    missing: dict[str, str] = {}
    now, once, key = threading.local(), threading.Lock(), {}
    work = Path(tempfile.mkdtemp(prefix="walk-"))

    class SavedAnswers(llm.LLMClient):
        def _chat_one(self, alias, provider, model_id, messages, *rest):
            now.alias, now.model_id, now.messages = alias, model_id, messages
            return super()._chat_one(alias, provider, model_id, messages, *rest)

        def _cache_file(self, request):
            f = super()._cache_file(request)
            asked[request] = now.alias
            if not f.exists():
                if not make_up or now.alias not in SOLVERS:
                    missing[request] = now.alias
                    raise llm.LLMError("no saved answer")
                with once:
                    if not key:
                        rows = (json.loads(x) for p in work.glob("run/items/*.jsonl") for x in open(p, encoding="utf-8"))
                        key.update(mock.build_answer_key(list(rows)))
                ask = now.messages[-1]["content"]   # the made-up models know a benchmark by its style
                ask += f"\n{mock.lookup(ask, key)[1]}-STYLE".upper()
                text = mock.respond(f"mock-solver-{SOLVERS.index(now.alias):02d}", [{"content": ask}], key)
                if request < "08":   # 3 of 100 can't be read, as with real models
                    text = "I can't decide."
                digest = sha256_text(text)
                llm._atomic_write(f, canonical_json({
                    "text": text, "thought_text": None, "raw_sha256": digest, "alias": now.alias, "provider": MADE_UP,
                    "model_requested": now.model_id, "model_reported": MADE_UP, "system_fingerprint": None, "usage": {},
                    "request_sha256": request, "response_sha256": digest, "timestamp_utc": utc_now()}))
            return f

    write = runner._write_jsonl

    def write_until_trials(path, rows):
        if path.name == "trials.jsonl":
            raise Stop(rows)
        write(path, rows)

    saved_answers_only()
    trials = None
    with patch.multiple(runner, LLMClient=SavedAnswers, _write_jsonl=write_until_trials, _setup_logging=lambda path: None,
                        score_item=lambda item, text: {"parsed": False, "pred": None, "correct": None},
                        score_creative=lambda item, text: {"n_parsed": 0}, parse_flag=lambda text: None):
        try:
            runner.run_study(CONFIG, "full", out_root=work, cache_dir=cache, run_id="run")
        except Stop as s:
            trials = s.args[0]
    rows = lambda folder: {p.stem: [json.loads(x) for x in open(p, encoding="utf-8")]   # noqa: E731
                           for p in sorted((work / "run" / folder).glob("*.jsonl"))}
    return dict(asked=asked, missing=missing, sets={k: len(v) for k, v in rows("items").items()},
                helpers={k: (sum(r["ok"] for r in v), len(v)) for k, v in rows("assistant").items()},
                questions=collections.Counter(t["solver"] for t in trials),
                unanswered=collections.Counter(t["solver"] for t in trials if t["status"] != "ok"))


def check(cache: Path, out: Path, finished: set[str]) -> None:
    models = {m["alias"]: {(m["provider"], m["model_id"]), (m.get("fallback_provider"), m.get("fallback_model_id"))}
              for m in CFG["assistants"] + CFG["solvers"]}
    facts = {a: dict(saved=0, first="9", last="", provider=set(), reported=set()) for a in models}
    damaged, listing, made_up = [], [], 0
    for f in sorted(cache.glob("*/*.json")):
        raw = f.read_bytes()
        d = json.loads(raw)
        listing.append(f"{sha256_bytes(raw)}  {f.parent.name}/{f.name}\n")
        source = (d["provider"], d["model_requested"])
        made_up += d["provider"] == MADE_UP
        if (d["request_sha256"] != f.stem or f.stem[:2] != f.parent.name or sha256_text(d["text"]) != d["response_sha256"]
                or (d["thought_text"] is None and d["raw_sha256"] != d["response_sha256"])
                or source not in models.get(d["alias"], ()) and d["provider"] != MADE_UP):
            damaged.append(f.stem)
            continue
        x = facts[d["alias"]]
        x["saved"] += 1
        x["first"], x["last"] = min(x["first"], d["timestamp_utc"]), max(x["last"], d["timestamp_utc"])
        x["provider"].add(d["provider"])
        x["reported"].add(d["model_reported"])
    w = walk(cache)
    need = collections.Counter(w["asked"].values())
    miss = collections.Counter(w["missing"].values())
    stop = [f"{len(damaged)} damaged or unknown files, for example {damaged[0]}"] if damaged else []
    stop += [f"question set {k}: {w['sets'].get(k)} of {n}" for k, n in SETS.items() if w["sets"].get(k) != n]
    if 0 < made_up < sum(facts[a]["saved"] for a in SOLVERS):
        stop.append("made-up and real answers are mixed")
    if made_up and os.environ.get("MODE") == "FINAL":
        stop.append("made-up answers can't be used in the final run")
    result, table = {}, ["| Model | Questions | Answers needed | Saved | Missing | First answer | Last answer |",
                         "|---|---|---|---|---|---|---|"]
    for a, x in facts.items():
        limit = CUT_OFF.get(a, 0) if a in finished or a in HELPERS else need[a]
        if miss[a] > limit or not need[a]:
            stop.append(f"{a}: {miss[a]} of {need[a]} answers are missing")
        asks = w["helpers"][a][1] if a in HELPERS else w["questions"][a]
        result[a] = dict(questions=asks, answers_needed=need[a], saved=need[a] - miss[a], missing=miss[a],
                         questions_without_answer=w["unanswered"][a], first_answer_utc=x["first"], last_answer_utc=x["last"],
                         provider=sorted(x["provider"]), model_reported=sorted(x["reported"]))
        if a in HELPERS:
            result[a]["usable_replies"] = w["helpers"][a][0]
        table.append(f"| {a} | {asks:,} | {need[a]:,} | {need[a] - miss[a]:,} | {miss[a]:,} | {x['first'][:10]} | "
                     f"{x['last'][:10]} |")
    not_needed = len(listing) - len(damaged) - len(set(w["asked"]) - set(w["missing"]))
    total = sum(w["questions"].values())
    fingerprint = sha256_text("".join(listing))
    out.write_text(json.dumps(dict(
        what="Which answers the study needs and which are saved. Nothing was scored.", checked_utc=utc_now(),
        commit=os.environ.get("GITHUB_SHA"), made_up_answers=made_up, files=len(listing), files_sha256=fingerprint,
        files_not_needed=not_needed, damaged=damaged, question_sets=w["sets"], questions=total,
        questions_without_answer=sum(w["unanswered"].values()), missing_requests=dict(sorted(w["missing"].items()))
        if sum(miss.values()) < 100 else sum(miss.values()), models=result, stop=stop), indent=1) + "\n", encoding="utf-8")
    lines = ["## Are all answers there? (no score is made here)", "", *table, "",
             f"{len(listing):,} files, {not_needed:,} of them not needed. {total:,} questions to {len(SOLVERS)} models, "
             f"{sum(w['unanswered'].values()):,} still without an answer. Question sets: "
             + ", ".join(f"{k} {n}" for k, n in w["sets"].items()) + ".",
             f"SHA-256 of the list of all files with their SHA-256: `{fingerprint}`", "",
             "**STOP:** " + "; ".join(stop) if stop else "**Every finished model has all its answers.**", ""]
    print("\n".join(lines))
    if summary := os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(summary, "a", encoding="utf-8") as s:
            s.write("\n".join(lines) + "\n")
    sys.exit(1 if stop else 0)


def pretend(real: Path, new: Path) -> None:
    for f in real.glob("*/*.json"):
        raw = f.read_bytes()
        if json.loads(raw)["alias"] in HELPERS:
            (new / f.parent.name).mkdir(parents=True, exist_ok=True)
            (new / f.parent.name / f.name).write_bytes(raw)
    w = walk(new, make_up=True)
    print(f"{len(w['asked']) - len(w['missing']):,} files: the real helper replies and made-up answers for every model")
    if w["missing"]:
        sys.exit(f"STOP: {len(w['missing'])} helper replies are missing")


# ------------------------------------------------------------------ weights
def weights(zips: Path, out: Path) -> None:
    """What the run log of every turn says: the Ollama version and the SHA-256 of the weights file that was loaded
    (ollama.log) and, when the turn ended by itself, Ollama's digest of the whole model (manifest.json)."""
    model = {tag: a for a, tag in TAG.items() if tag}
    count = collections.Counter
    seen = {a: dict(turns=0, weights_file=count(), weights_sha256=count(), ollama=count()) for a in model.values()}
    for z in sorted(zips.glob("runlog-*.zip")):
        alias = next((a for a in sorted(seen, key=len, reverse=True) if z.name.startswith(f"runlog-{a}-")), None)
        with zipfile.ZipFile(z) as zf:
            digests, versions, files, logs = set(), set(), set(), 0
            for n in zf.namelist():
                if n.endswith("manifest.json"):
                    for tag, digest in (json.loads(zf.read(n)).get("ollama_digests") or {}).items():
                        if tag in model and digest != "not pulled":
                            digests.add((model[tag], digest))
                elif n.endswith("ollama.log"):
                    log = zf.read(n).decode("utf-8", "ignore")
                    logs += 1
                    versions |= set(re.findall(r"version (\d+\.\d+\.\d+)", log))
                    files |= set(re.findall(r"--model \S*?sha256-([0-9a-f]{64})", log))
        for a, digest in digests:
            seen[a]["weights_sha256"][digest] += 1
        if alias and logs:
            seen[alias]["turns"] += 1
            seen[alias]["ollama"].update(versions)
            seen[alias]["weights_file"].update(files or ["none loaded"])
    for a, digest in KAGGLE_WEIGHTS.items():
        seen[a]["weights_sha256"][digest] += 1
        seen[a]["note"] = f"Ollama on Kaggle: {KAGGLE_OLLAMA}"
    out.write_text(json.dumps(seen, indent=1) + "\n", encoding="utf-8")
    print("| Model | Turns with a log | Weights file loaded (SHA-256: turns) | Ollama's digest (turns) | Ollama (version: turns) |\n"
          "|---|---|---|---|---|")
    for a, x in seen.items():
        cell = lambda c: ", ".join(f"{k[:12]}: {n}" for k, n in sorted(c.items())) or "none"   # noqa: E731
        print(f"| {a} | {x['turns']} | {cell(x['weights_file'])} | {cell(x['weights_sha256'])} | "
              f"{KAGGLE_OLLAMA if a in KAGGLE else cell(x['ollama'])} |")


def same_weights(known: Path) -> None:
    here = runner._ollama_digests([TAG[a] for a in CUT_OFF])
    before = json.loads(known.read_text(encoding="utf-8"))
    other = [a for a in CUT_OFF if here.get(TAG[a]) not in before[a]["weights_sha256"]]
    for a in CUT_OFF:
        print(f"{a} ({TAG[a]}): {here.get(TAG[a])}", "OTHER WEIGHTS than before" if a in other else "the same weights as before")
    sys.exit(1 if other else 0)


# ------------------------------------------------------------ run and after
def in_registered_order(names) -> list[str]:
    there = set(names)
    return [h for h in HELPERS if h in there]


def run_study(cache: Path, runs: Path, run_id: str) -> None:
    from logicxai.__main__ import main
    if os.environ.get("PYTHONHASHSEED") != "0":   # else a few averages differ in their 16th digit from run to run
        os.execve(sys.executable, [sys.executable, *sys.argv], {**os.environ, "PYTHONHASHSEED": "0"})
    saved_answers_only()
    os.environ["LOGICXAI_TIMEOUT"] = "1800"   # as in fullrun/gh_shard.sh: a slow machine needs minutes for an answer
    with patch.object(tables, "sorted", in_registered_order, create=True):   # its only use: the order of the helpers (R2)
        main(["run", "--profile", "full", "--cache", str(cache), "--out", str(runs), "--run-id", run_id])


def after(run: Path, checked: Path) -> None:
    import check_report
    import second_look
    m, c = (json.loads(p.read_text(encoding="utf-8")) for p in (run / "manifest.json", checked))
    trials, items = m["stages"]["trials"], m["stages"]["items"]
    failed = [x["id"] for x in m["self_checks"] if x["result"] == "FAIL"]
    tests = {
        "the study files are the registered ones": m["freeze"]["status"] == "MATCHES_FREEZE",
        "the registered study with the registered questions": (m["profile"], m["item_set"], m["lock"]["ok"])
        == ("full", "registered", True) and items["counts"] == SETS,
        "the packages have the pinned versions": m["library_deviations"] == [],
        "the run ended by itself": m.get("status") is None and bool(m.get("finished_utc")),
        f"every question was asked ({trials['n']:,})": trials["n"] == c["questions"],
        f"answers missing: {trials['api_errors']}, at most the {c['questions_without_answer']} known ones":
            trials["api_errors"] <= c["questions_without_answer"],
        "the answer parser passed its test (gate G1)": m["gates"]["G1"]["pass"],
        f"self-checks C1 to C12, failed: {', '.join(failed) or 'none'}": not failed,
        "every file matches its SHA-256": verify_sha256sums(run) == [],
        "every number in the report is traced to the results": check_report.check(run),
        "a second, separate calculation finds the same (see above)": second_look.compare(run),
    }
    print("\n".join(("ok    " if good else "FAIL  ") + name for name, good in tests.items()))
    sys.exit(0 if all(tests.values()) else 1)


if __name__ == "__main__":
    cmd, args = (sys.argv + [""])[1], sys.argv[2:]
    final = "--final" in args
    paths = [Path(a) for a in args if not a.startswith("--")]
    if cmd == "collect":
        collect(paths[0], final)
    elif cmd == "questions":
        questions()
    elif cmd == "check":
        named = json.loads(args[args.index("--finished") + 1]) if "--finished" in args else []
        check(paths[0], paths[1], set(SOLVERS) if final else {*named, *KAGGLE})
    elif cmd == "weights":
        weights(paths[0], paths[1])
    elif cmd == "same-weights":
        same_weights(paths[0])
    elif cmd == "run":
        run_study(paths[0], paths[1], args[2])
    elif cmd == "after":
        after(paths[0], paths[1])
    elif cmd == "strip":
        strip(paths[0])
    elif cmd == "fill":
        fill(paths[0])
    elif cmd == "pretend":
        pretend(paths[0], paths[1])
    else:
        raise SystemExit(__doc__)
