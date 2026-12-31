# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""Answer-cache storage for the GitHub Actions full run (deviation R1).

  python fullrun/gh_cache.py fetch NAME [NAME ...] --into DIR   every kept copy of each name -> DIR (newest first)
  python fullrun/gh_cache.py has NAME                            exit 0 if an artifact NAME exists
  python fullrun/gh_cache.py seed DIR [--shard NAME | --all]     unpack fullrun/seed/**/*.tgz into DIR
      (a seed named <shard>__<tag>.tgz goes only to that shard; any other seed goes to every shard)
  python fullrun/gh_cache.py prune NAME --keep K                 delete older copies of NAME, keep newest K
  python fullrun/gh_cache.py finished                            the names to renew: every finished part, and "api"
  python fullrun/gh_cache.py check DIR PART                      count PART's answers in DIR; exit 1 if any model lacks some
  python fullrun/gh_cache.py logs DIR [--first K]                every turn's run log -> DIR, one zip each

Artifacts hold a cache.tgz (the whole cache of one shard). Runs inside Actions with GITHUB_TOKEN
(actions: read; prune needs actions: write). Unpacking only adds files: an answer already present is
never replaced. A newer cache artifact always contains the older one (restore, add, save), so prune
only deletes an older copy that is not larger than the newest one. fetch unpacks the newest copy first and
then the older kept copies, which can only add answers the newest one lacks. A failed download of the
newest copy stops with an error, so a job never runs (and saves) a cache it could not restore.
GitHub deletes an artifact after 90 days. finished, check and logs serve .github/workflows/keep-answers.yml, which
saves the finished parts and the run logs again every month. "api" is cache-api, the helper replies of 15 Dec 2026.
"""
import collections, io, json, os, sys, tarfile, time, urllib.error, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = os.environ.get("GITHUB_REPOSITORY", "keyur140/logic-x-ai")
API = "https://api.github.com/repos/" + REPO


def _get(url, tries=4):
    for k in range(tries):
        req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
        # unredirected: an artifact download answers with a redirect to a signed storage URL, and that
        # storage refuses any request that still carries the GitHub token (HTTP 401)
        req.add_unredirected_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        try:
            return urllib.request.urlopen(req, timeout=600).read()
        except urllib.error.URLError as e:  # HTTPError included
            if k == tries - 1 or getattr(e, "code", None) in (401, 404):
                raise
            print("retrying after", e, flush=True)
            time.sleep(15 * (k + 1))


def _all(name):
    arts = json.loads(_get(f"{API}/actions/artifacts?name={name}&per_page=100"))["artifacts"]
    return sorted((a for a in arts if not a["expired"]), key=lambda a: a["created_at"], reverse=True)


def _starting_with(prefix):
    """Every kept artifact whose name starts with prefix (an artifact can't be looked up by a part of its name)."""
    found, page = {}, 0
    while True:
        page += 1
        arts = json.loads(_get(f"{API}/actions/artifacts?per_page=100&page={page}"))["artifacts"]
        found.update((a["id"], a) for a in arts if a["name"].startswith(prefix) and not a["expired"])
        if len(arts) < 100:
            return list(found.values())


def newest(name):
    arts = _all(name)
    return arts[0] if arts else None


def prune(name, keep):
    arts = _all(name)
    if len(arts) <= keep:
        return
    top = arts[0]["size_in_bytes"]
    for a in arts[keep:]:
        if a["size_in_bytes"] <= top:
            req = urllib.request.Request(f"{API}/actions/artifacts/{a['id']}", method="DELETE")
            req.add_unredirected_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
            urllib.request.urlopen(req, timeout=60)
            print("pruned", name, a["id"], a["created_at"], a["size_in_bytes"])
        else:
            print("kept (larger than newest)", name, a["id"])


def unpack_tgz(fileobj, into: Path) -> int:
    n = 0
    with tarfile.open(fileobj=fileobj, mode="r:*") as tf:
        for m in tf.getmembers():
            if not m.isfile() or ".." in m.name or m.name.startswith("/"):
                continue
            out = into / m.name
            if out.exists():
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(tf.extractfile(m).read())
            n += 1
    return n


def main():
    cmd = sys.argv[1]
    if cmd == "has":
        sys.exit(0 if newest(sys.argv[2]) else 1)
    if cmd == "prune":
        prune(sys.argv[2], int(sys.argv[sys.argv.index("--keep") + 1]))
        return
    if cmd == "finished":
        print(json.dumps(["api"] + sorted({a["name"].removeprefix("done-") for a in _starting_with("done-")})))
        return
    if cmd == "check":
        import yaml
        have = collections.Counter(json.loads(f.read_bytes()).get("alias") for f in Path(sys.argv[2]).glob("*/*.json"))
        solvers = yaml.safe_load(open("configs/study.yaml", encoding="utf-8"))["solvers"]
        models = [s["alias"] for s in solvers if s["alias"] == sys.argv[3]
                  or (sys.argv[3] == "api-solvers" and s["provider"] in ("groq", "google"))]   # none in a helper's part
        print(sys.argv[3], "holds", sum(have.values()), "files")
        if models:   # fullrun/progress.py reads this line
            print("answers saved so far:", ", ".join(f"{a} {have[a]}" for a in models))
        # a complete model has 7,546 answers, or a few less when Ollama stopped some (R1 update of 22 Dec 2026)
        sys.exit(0 if have and all(have[a] >= 7500 for a in models) else "answers are missing, so nothing is saved")
    if cmd == "logs":
        into = Path(sys.argv[2]); into.mkdir(parents=True, exist_ok=True)
        first = int(sys.argv[sys.argv.index("--first") + 1]) if "--first" in sys.argv else None
        new = [a for a in _starting_with("runlog-") if not (into / (a["name"] + ".zip")).exists()][:first]
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(lambda a: (into / (a["name"] + ".zip")).write_bytes(_get(a["archive_download_url"])), new))
        print("run logs added:", len(new), "| now kept:", len(list(into.glob("*.zip"))))
        return
    if cmd == "seed":
        into = Path(sys.argv[2]); into.mkdir(parents=True, exist_ok=True)
        shard = sys.argv[sys.argv.index("--shard") + 1] if "--shard" in sys.argv else None
        # model answers collected outside Actions sit in seed/runs/ (binary run output, which the
        # frozen no-email test skips, like every runs/ folder); seed/ itself holds the helper seed
        for t in sorted(Path(__file__).with_name("seed").rglob("*.tgz"), key=lambda t: t.name):
            owner = t.name.split("__")[0] if "__" in t.name else None
            if owner and "--all" not in sys.argv and owner != shard:
                continue
            print(t.name, "added", unpack_tgz(open(t, "rb"), into))
        return
    if cmd == "fetch":
        i = sys.argv.index("--into"); into = Path(sys.argv[i + 1]); into.mkdir(parents=True, exist_ok=True)
        for name in sys.argv[2:i]:
            arts = _all(name)
            if not arts:
                print(name, "no artifact yet"); continue
            for k, a in enumerate(arts):  # newest first; an older kept copy only adds what the newest lacks
                try:
                    z = zipfile.ZipFile(io.BytesIO(_get(a["archive_download_url"])))
                except urllib.error.HTTPError as e:
                    if k == 0 or e.code != 404:
                        raise
                    print(name, "older copy", a["id"], "was pruned meanwhile"); continue
                n = sum(unpack_tgz(io.BytesIO(z.read(f)), into) for f in z.namelist() if f.endswith(".tgz"))
                print(name, "from run", a["workflow_run"]["id"], a["created_at"], "added", n, flush=True)
        return
    raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
