#!/usr/bin/env bash
# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
# One GitHub Actions job of the full run (deviation R1): fill the answer cache for one shard.
#   bash fullrun/gh_shard.sh SHARD
#   SHARD = assist-<helper alias>   the helper AI's replies, called on its free API (the only shards that call them)
#         = api-solvers             every API-hosted solver (Groq, Google) side by side on their free APIs;
#                                   helper replies are read from the cache only
#         = <solver alias>          a local solver in Ollama on the runner's CPU; no request leaves the runner
# Used by .github/workflows/fullrun.yml (API parts) and fullrun-local.yml (local models, at most 6 at once).
# Restores the cache from the saved artifacts, runs until done or the time budget ends, then
# leaves .fullrun/cache.tgz (the whole cache) for upload. Writes .fullrun/status (done|partial|skip)
# and .fullrun/chain (yes when another turn should follow). .fullrun/started marks that the run began,
# so the workflow can still save what was collected if the job is cancelled or fails.
# PART (fullrun-local.yml): a local model's turn is run in parts, and the workflow saves the cache after
# each part. Part 2+ reuses the restored cache, starts Ollama afresh and runs only when the part before ran
# out of time (it then leaves .fullrun/more).
set -uo pipefail
OLLAMA_VERSION=0.40.25   # the same Ollama for every local job; until 22 Dec 2026 each turn took the newest one
ALIAS="$1"; BUDGET="${BUDGET_MIN:-320}"
W=.fullrun; mkdir -p $W; CACHE=$W/cache; OUT=$W/runs
PART="${PART:-1}"; rm -f $W/more
python -m logicxai status | grep -q '"MATCHES_FREEZE"' || { echo "freeze does not match"; exit 1; }
if python fullrun/gh_cache.py has "done-$ALIAS"; then echo skip > $W/status; echo "already done"; exit 0; fi
ASSIST=$(python -c "import yaml; print(' '.join('cache-assist-' + a['alias'] for a in yaml.safe_load(open('configs/study.yaml'))['assistants']))")
if [ "$PART" = 1 ]; then
# newest seed answers (collected outside Actions) may sit on the working branch
git fetch -q --depth 1 origin claude/project-thread-l0u4wo 2>/dev/null \
  && git checkout FETCH_HEAD -- fullrun/seed 2>/dev/null || true
python fullrun/gh_cache.py seed $CACHE --shard "$ALIAS"
python fullrun/gh_cache.py fetch cache-api $ASSIST "cache-$ALIAS" --into $CACHE \
  || { echo "could not restore the saved answers; stopping, so no turn redoes old work"; exit 1; }
fi
# LLAMA_ARG_CACHE_RAM=0: Ollama's model server otherwise keeps earlier prompts in memory for reuse, up to 8 GB,
# which made the 9-14B models run out of memory. It is a speed feature only and saves no time here; answers
# with and without it were identical in our test (fullrun/DEVIATIONS_RUN.md, R1 update of 21 Dec 2026)
start_ollama() {  # start (or restart) the server and wait until it answers
  if pkill -x ollama 2>/dev/null; then   # let it stop its model process itself; force it only after 30 s
    for _ in $(seq 30); do pgrep -x ollama > /dev/null || break; sleep 1; done
    pkill -9 -x ollama 2>/dev/null; sleep 1
  fi
  (LLAMA_ARG_CACHE_RAM=0 OLLAMA_KEEP_ALIVE=24h $HOME/bin/ollama serve >> $W/ollama.log 2>&1 &)
  for _ in $(seq 60); do curl -fs http://127.0.0.1:11434/ > /dev/null && return 0; sleep 1; done
  echo "ollama did not start"; return 1
}
# Get the four benchmarks (pinned revisions) before the run, which then needs no Hugging Face access. Try 0 only
# looks on this machine (part 2+ finds part 1's copy). Hugging Face sometimes refuses a shared runner for a while
# (HTTP 429), so part 1 tries three times. If it still refuses, the run asks only the other questions, and the
# finished check below keeps the model open until a later turn has asked the missing ones. The time spent here
# is taken off the turn's time budget, so a job never runs longer than planned.
warm_benchmarks() {
  local t off t0=$SECONDS tries="0 1"; [ "$PART" != 1 ] || tries="0 1 2 3"
  for t in $tries; do
    off=0; [ $t != 0 ] || off=1
    [ $t -lt 2 ] || sleep "${HF_WAIT:-150}"
    HF_HUB_OFFLINE=$off HF_DATASETS_OFFLINE=$off python - $t <<'PY' && break
import sys, yaml
from logicxai.benchmarks import load_benchmark
c, bad = yaml.safe_load(open("configs/study.yaml")), []
for name, n in c["profiles"]["full"]["benchmarks"].items():
    try:
        print("benchmark", name, len(load_benchmark(name, n, int(c["study"]["seed"]), c["benchmark_revisions"][name])))
    except Exception as e:
        bad.append(name)
        if sys.argv[1] != "0":
            print("benchmark", name, "not loaded:", type(e).__name__, str(e)[:160])
sys.exit(1 if bad else 0)
PY
  done
  BUDGET=$((BUDGET - (SECONDS - t0) / 60))
  export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
}
case "$ALIAS" in
  assist-*)
    python fullrun/make_shard_config.py $W/shard.yaml --assistants-only --assistant "${ALIAS#assist-}"
    EXTRA="--until-done --wait-minutes 30" ;;
  api-solvers)
    SOLVERS=$(python -c "import yaml; print(','.join(s['alias'] for s in yaml.safe_load(open('configs/study.yaml'))['solvers'] if s['provider'] in ('groq', 'google')))")
    python fullrun/make_shard_config.py $W/shard.yaml --solvers "$SOLVERS" --assistants-from-cache
    # the helper AIs point at this local stub, which refuses every request at once (HTTP 501)
    mkdir -p $W/stub
    python -m http.server 18999 --bind 127.0.0.1 --directory $W/stub > $W/stub.log 2>&1 &
    STUB=$!; trap 'kill $STUB 2>/dev/null' EXIT
    export OLLAMA_BASE_URL=http://127.0.0.1:18999
    unset MISTRAL_API_KEY || true
    warm_benchmarks
    # Groq's free daily limit gives back one request every 14.4 minutes per key and model, and saves up to 100.
    # So this turn does not wait for single requests (that kept a machine busy all day, and one key stayed full
    # while the run waited for the other): it uses up what both keys have saved, stops, and the schedule in
    # fullrun.yml starts the next turn. Only the waiting changes, no request.
    export LOGICXAI_MAX_CAP_WAIT=0
    EXTRA="" ;;
  *)
    python fullrun/make_shard_config.py $W/shard.yaml --solvers "$ALIAS"
    # local shards never call an API: placeholder keys only let cached assistant replies be read
    # LOGICXAI_TIMEOUT: a CPU runner needs up to ~10 min for a long 'careful' answer of a 14B model; the
    # default 120 s wait would cut it off and the answer could never be collected (changes no request)
    # LOGICXAI_MAX_RETRIES: the registered 6 tries per answer; 1 only while helper replies are still missing
    # (each missing reply would otherwise be waited for in vain)
    TRIES=6; for a in $ASSIST; do python fullrun/gh_cache.py has "done-${a#cache-}" || TRIES=1; done
    export GROQ_API_KEY=cache-only GOOGLE_API_KEY=cache-only LOGICXAI_MAX_RETRIES=$TRIES LOGICXAI_TIMEOUT=1800
    unset MISTRAL_API_KEY GROQ_API_KEY_2 GROQ_API_KEY_3 || true
    if [ "$PART" = 1 ]; then
    curl -fsSL "https://ollama.com/download/ollama-linux-amd64.tar.zst?version=$OLLAMA_VERSION" | zstd -d | tar -x -C $HOME \
      --exclude='lib/ollama/cuda*' --exclude='lib/ollama/rocm*' --exclude='lib/ollama/vulkan*'
    fi
    start_ollama || exit 1
    if [ "$PART" = 1 ]; then
    TAG=$(python - "$ALIAS" <<'PY'
import sys, yaml
for s in yaml.safe_load(open("configs/study.yaml"))["solvers"]:
    if s["alias"] == sys.argv[1]:
        print(s["model_id"] if s["provider"] == "ollama" else s["fallback_model_id"])
PY
)
    $HOME/bin/ollama pull "$TAG" > $W/pull.log 2>&1 || { tail -c 400 $W/pull.log; echo "ollama pull $TAG failed"; exit 1; }
    # which Ollama and which exact weights answered in this turn (also in the run's manifest and ollama.log)
    python - <<'PY' || true
import json, urllib.request as u
api = "http://127.0.0.1:11434/api/"
v = json.load(u.urlopen(api + "version", timeout=10))["version"]
for m in json.load(u.urlopen(api + "tags", timeout=10))["models"]:
    print(f"ollama {v}: {m['name']} sha256:{m['digest']}")
PY
    fi
    EXTRA=""
    warm_benchmarks
    # and no request can leave the runner: API hosts go to a dead proxy, Ollama stays local
    export HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 NO_PROXY=127.0.0.1,localhost ;;
esac
[ -f $W/before ] || find $CACHE -name '*.json' | wc -l > $W/before   # counted once per job (all parts)
before=$(cat $W/before)
touch $W/started
# memory and disk every 10 min in the job log, to tell why a runner is lost (read-only)
( while sleep 600; do echo "[$(date -u +%H:%M)] $(free -m | awk '/Mem/{print "mem used " $3 "/" $2 " MB"} /Swap/{print "swap used " $3 " MB"}' | paste -sd' ') disk $(df -h / | awk 'NR==2{print $5}')"; done ) &
MON=$!
RUNID="fill-$ALIAS-${GITHUB_RUN_ID:-local}"; [ "$PART" = 1 ] || RUNID="$RUNID-p$PART"
RUN=$OUT/$RUNID   # the folder of THIS part; everything below reads only this one
timeout "${BUDGET}m" python -m logicxai run --profile full --config $W/shard.yaml --cache $CACHE --out $OUT   --run-id "$RUNID" $EXTRA
rc=$?
kill $MON 2>/dev/null; pkill -P $MON 2>/dev/null; pkill -f "sleep 600" 2>/dev/null   # its sleep would keep the log pipe open
after=$(find $CACHE -name '*.json' | wc -l)
echo "exit $rc; cache files $before -> $after"
[ ! -f $W/ollama.log ] || grep -oE "prompt cache is (enabled|disabled)" $W/ollama.log | sort | uniq -c   # proof of the setting above
tar -czf $W/cache.tgz -C $CACHE .
# summary for the job log (read-only): helper replies per helper AI, and every failed solver answer by
# cause, so a failure can be traced from the log alone (the run's own logs are only in the artifact)
python - $RUN $CACHE $W/shard.yaml <<'PY' || true
import collections, glob, json, sys, yaml
run = sys.argv[1] + "/"
want = yaml.safe_load(open(sys.argv[3]))["profiles"]["full"].get("solver_aliases") or []
if want:
    have = collections.Counter(json.load(open(f)).get("alias") for f in glob.glob(sys.argv[2] + "/*/*.json"))
    print("answers saved so far:", ", ".join(f"{a} {have[a]}" for a in want))
for f in sorted(glob.glob(run + "assistant/*.jsonl")):
    rows = [json.loads(l) for l in open(f)]
    wait = sum(1 for r in rows if not r["ok"] and (r.get("deferred") or any(
        str(x).startswith("api:") or "all routes failed" in str(x) for x in r.get("failures", []))))
    ok = sum(r["ok"] for r in rows)
    print(f"helper {rows[0]['assistant'] if rows else f}: {len(rows)} items, {ok} usable, "
          f"{len(rows) - ok - wait} failed the registered checks, {wait} not available yet")
try:
    trials = [json.loads(l) for l in open(run + "raw/trials.jsonl")]
except FileNotFoundError:
    print("solver answers: run stopped before the end of its trials (time limit or pause)"); sys.exit()
bad = [t for t in trials if t["status"] != "ok"]
print(f"solver answers: {len(trials)} trials, {len(trials) - len(bad)} answered, {len(bad)} failed")
for (mode, fam, err), n in collections.Counter(
        (t["mode"], t.get("family"), (t.get("error") or t["status"])[:160]) for t in bad).most_common(12):
    print(f"  failed {n}x  mode={mode} family={fam}  {err}")
# the underlying cause of each failed call (the trial only keeps "gave up after N tries")
solvers = {t["solver"] for t in trials}
calls = collections.Counter()
try:
    for l in open(run + "logs/llm_calls.jsonl"):
        c = json.loads(l)
        if c.get("status") not in ("ok", None) and c.get("alias") in solvers:
            calls[(c["alias"], c["status"], str(c.get("error"))[:160])] += 1
except FileNotFoundError:
    pass
for (alias, status, err), n in calls.most_common(12):
    print(f"  call {status} {n}x  {alias}  {err}")
PY
# done = finished cleanly, all question sets were loaded in full (the frozen code goes on without a benchmark
# that Hugging Face refuses), every assistant reply was available (no failed/deferred assistant rows)
# AND no solver answer is still open. A failed answer is not cached, so it has to be asked again. The one
# exception: Ollama stops a model that repeats the same token without end ("token repeat limit") and returns
# an error instead of a text. At temperature 0 with a fixed seed that happens on every try, so after the
# registered 6 tries such an answer is final: it stays missing and the registered code counts it as an
# API-level failure (preregistration 3.5 and 5.4, gate G3).
st=partial
if [ $rc -eq 0 ]; then
  python - $RUN $W/shard.yaml <<'PY' && st=done
import collections, glob, json, sys, yaml
run = sys.argv[1] + "/"
m = json.load(open(run + "manifest.json"))
prof = yaml.safe_load(open(sys.argv[2]))["profiles"]["full"]
have = (m.get("stages", {}).get("items") or {}).get("counts", {})
short = sorted(f for f, n in {**prof["items"], **prof["benchmarks"]}.items() if have.get(f) != n) if m["solvers"] else []
if short:
    print("question sets not loaded in this turn:", ", ".join(short), "- not finished")
rows = [json.loads(l) for f in glob.glob(run + "assistant/*.jsonl") for l in open(f)]
miss = sum(1 for r in rows if not r["ok"] and (r.get("deferred") or any(str(x).startswith("api:") or "all routes failed" in str(x) for x in r.get("failures", []))))
err = (m.get("stages", {}).get("trials") or {}).get("api_errors", 0)
solvers = {s["alias"] for s in m["solvers"]}
loops, other, good = collections.Counter(), set(), set()   # per request: tries stopped by the repeat limit / any other problem / answered
if err:
    for l in open(run + "logs/llm_calls.jsonl"):
        c = json.loads(l)
        if c.get("alias") in solvers:
            if c.get("status") == "ok":
                good.add(c["request_sha256"])
            elif "token repeat limit" in str(c.get("error")):
                loops[c["request_sha256"]] += 1
            else:
                other.add(c["request_sha256"])
loops = {k: n for k, n in loops.items() if k not in good}
final = bool(loops) and not (other - good) and min(loops.values()) >= 6
print("assistant rows:", len(rows), "not yet available:", miss, "| solver answers that failed:", err,
      f"({len(loops)} questions stopped by Ollama's token repeat limit on all of {min(loops.values())}+ tries: final)" if final else "")
sys.exit(0 if rows and miss == 0 and not short and (err == 0 or final) and m.get("status") != "paused_daily_limit" else 1)
PY
fi
echo $st > $W/status; echo "status: $st"
# another turn at once only if this one made progress or ran out of time (never spin on a stuck shard), and not
# when it stopped because the free daily limits are used up (exit code 3; the schedule starts the next turn)
if [ "$st" = partial ] && [ $rc -ne 3 ] && { [ "$after" -gt "$before" ] || [ $rc -eq 124 ]; }; then echo yes > $W/chain; else echo no > $W/chain; fi
# a later part of the same job only when this part ran out of time
if [ "$st" = partial ] && [ $rc -eq 124 ]; then touch $W/more; fi
# assist-* shard: once every reply of its helper AI exists, print them once into this job's log (between
# markers, with their SHA-256) and keep them as artifact export-<shard>. Machines that cannot read Actions
# artifacts (the Kaggle GPU shard) get the identical replies from there.
if [[ "$ALIAS" == assist-* ]] && ! python fullrun/gh_cache.py has "export-$ALIAS"; then
  python - $RUN $CACHE $W/assist_export.tgz <<'PY'
import glob, json, sys, tarfile
from pathlib import Path
run, cache, tgz = sys.argv[1] + "/", Path(sys.argv[2]), sys.argv[3]
rows = [json.loads(l) for f in glob.glob(run + "assistant/*.jsonl") for l in open(f)]
miss = sum(1 for r in rows if not r["ok"] and (r.get("deferred") or any(str(x).startswith("api:") or "all routes failed" in str(x) for x in r.get("failures", []))))
names = {r["assistant"] for r in rows}   # the helper AI(s) this shard ran
per = {n: sum(r["assistant"] == n for r in rows) for n in names}
if miss or min(per.values()) == 0 or len(set(per.values())) != 1:
    print("assistant replies not complete yet:", per, "missing", miss); sys.exit(0)
files = sorted(f for f in cache.rglob("*.json") if json.loads(f.read_text()).get("alias") in names)
with tarfile.open(tgz, "w:gz") as tf:
    for f in files:
        tf.add(f, arcname=str(f.relative_to(cache)))
print("assistant replies complete:", len(rows), "rows,", len(files), "cache files")
PY
  if [ -f $W/assist_export.tgz ]; then
    echo "=====ASSIST-EXPORT-BEGIN shard=$ALIAS sha256=$(sha256sum $W/assist_export.tgz | cut -d' ' -f1)====="
    base64 -w 76 $W/assist_export.tgz
    echo "=====ASSIST-EXPORT-END====="
  fi
fi
exit 0
