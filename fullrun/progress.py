# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""Writes the wiki page "Live progress" of the confirmatory run: how many answers are saved, never a score.

    python3 fullrun/progress.py OUT.md

Runs inside Actions with GITHUB_TOKEN (.github/workflows/live-progress.yml). For every model it opens the log of
the newest finished job that saved answers and reads one line, "answers saved so far" (logs from before 22 Dec
2026: "cache files A -> B"). No answer is opened. A model on GitHub is complete when its done-<model> mark exists
(the rule is in fullrun/gh_shard.sh); a model on an API or on Kaggle is complete when all its answers are saved.
"""
import datetime, json, re, sys, tarfile, urllib.error
from pathlib import Path

import yaml

import gh_cache

HERE = Path(__file__).resolve().parent
FULL = 7546     # answers of a complete model: 7,621 questions, 75 of them share a request with another one
HELPER = 2759   # saved helper replies that every job's cache holds as well
API_NAMES = {"groq": "Groq (free API)", "google": "Google (free API)"}
runs: dict[int, list] = {}   # run id -> its jobs


def from_log(job: str):
    """({model: saved answers}, time) from the newest finished job of this name that left a log."""
    for art in gh_cache._all(f"cache-{job}"):   # newest first
        rid = art["workflow_run"]["id"]
        if rid not in runs:
            runs[rid] = json.loads(gh_cache._get(f"{gh_cache.API}/actions/runs/{rid}/jobs?per_page=100"))["jobs"]
        for j in runs[rid]:
            if j["name"] != f"shard ({job})" or j["status"] != "completed":
                continue
            try:
                log = gh_cache._get(f"{gh_cache.API}/actions/jobs/{j['id']}/logs", tries=2).decode("utf-8", "ignore")
            except urllib.error.HTTPError as e:
                if e.code in (404, 410):   # a lost machine leaves no log
                    continue
                raise
            if line := re.findall(r"answers saved so far: (.+)", log):
                pairs = (x.rsplit(" ", 1) for x in line[-1].strip().split(", "))
                return {k: int(v) for k, v in pairs}, j["completed_at"]
            if files := re.findall(r"cache files \d+ -> (\d+)", log):
                return {job: max(0, int(files[-1]) - HELPER)}, j["completed_at"]
    return {}, None


def from_kaggle(alias: str) -> int:
    """Saved answers of a model that ran on the Kaggle GPU (its files are in fullrun/seed/runs/)."""
    names = set()
    for t in (HERE / "seed" / "runs").glob(f"{alias}__*.tgz"):
        with tarfile.open(t) as tf:
            names |= {Path(m.name).name for m in tf.getmembers() if m.name.endswith(".json")}
    return len(names)


def collect() -> list[dict]:
    cfg = yaml.safe_load((HERE.parent / "configs" / "study.yaml").read_text(encoding="utf-8"))
    gpu = set((HERE / "GPU_SHARDS").read_text().split())
    api, api_time = from_log("api-solvers")
    rows = []
    for s in cfg["solvers"]:
        a = s["alias"]
        if a in gpu:
            where, n, when = "Kaggle GPU", from_kaggle(a), None
        elif s["provider"] in API_NAMES:
            where, n, when = API_NAMES[s["provider"]], api.get(a, 0), api_time
        else:
            got, when = from_log(a)
            where, n = "GitHub", got.get(a, 0)
        done = gh_cache.newest(f"done-{a}") is not None if where == "GitHub" else n >= FULL
        rows.append(dict(alias=a, size=s["params_b"], where=where, n=n, when=when, done=done))
    return rows


def page(rows: list[dict], now: datetime.datetime) -> str:
    day = lambda t: f"{t.day} {t:%b}, {t:%H:%M}"
    bar = lambda pct: "█" * (pct // 10) + "░" * (10 - pct // 10) + f" {pct}%"
    total, want = sum(r["n"] for r in rows), FULL * len(rows)
    todo = sorted((r for r in rows if not r["done"]), key=lambda r: -r["n"])
    done = [r for r in rows if r["done"]]
    L = ["# Live progress of the confirmatory run", "",
         f"*This page updates itself a few times a day. Last update: {now.day} {now:%B %Y, %H:%M} UTC.*", "",
         f"**{100 * total // want}% of all answers are in** ({total:,} of {want:,}). "
         f"**{len(done)} of {len(rows)} models are complete.**", ""]
    if todo:
        L += ["## Still running", "", "| Model | Size | Runs on | Answers saved | Share | Counted (UTC) |",
              "|---|---|---|---|---|---|"]
        for r in todo:
            when = day(datetime.datetime.fromisoformat(r["when"].replace("Z", "+00:00"))) if r["when"] else "not yet"
            L.append(f"| {r['alias']} | {r['size']:g}B | {r['where']} | {r['n']:,} of {FULL:,} | "
                     f"{bar(100 * r['n'] // FULL)} | {when} |")
        L += ["", "Counted at the end of each model's last finished job, so the real number is a little higher.", ""]
    L += ["## Complete", "", "| Model | Size | Ran on | Answers saved |", "|---|---|---|---|"]
    for r in done:
        cut = f" ({FULL - r['n']} cut off by Ollama, see below)" if r["n"] < FULL else ""
        L.append(f"| {r['alias']} | {r['size']:g}B | {r['where']} | {r['n']:,} of {FULL:,}{cut} |")
    L += ["", "## How to read this", "",
          "- Each model gets 7,621 questions. 75 of them send exactly the same request as another question, so "
          f"{FULL:,} saved answers make a model complete.",
          "- **This page counts answers. It never shows a score.** Scores are made once, in the final run, after the last "
          "answer is in.",
          "- *Cut off by Ollama:* the model repeated itself without end, and Ollama stopped it on all 6 registered tries. "
          "The final run asks for these answers once more.",
          "- Where the models run, what sets the pace and when it should finish: [Confirmatory run](Confirmatory-run).",
          "", "*Made by [`fullrun/progress.py`](https://github.com/keyur140/logic-x-ai/blob/main/fullrun/progress.py) "
          "from the public job logs. Author: KEYUR SHAILESHKUMAR PATEL.*", ""]
    return "\n".join(L)


if __name__ == "__main__":
    rows = collect()
    if len(sys.argv) != 2 or not any(r["n"] for r in rows):
        raise SystemExit(__doc__ if len(sys.argv) != 2 else "no counts found; page not written")
    Path(sys.argv[1]).write_text(page(rows, datetime.datetime.now(datetime.timezone.utc)), encoding="utf-8")
    print(f"{sum(r['done'] for r in rows)} of {len(rows)} models complete, {sum(r['n'] for r in rows):,} answers")
