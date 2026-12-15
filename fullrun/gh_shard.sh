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
# each part. Part 2+ reuses the restored cache and the running Ollama of part 1, and runs only when the
# part before ran out of time (it then leaves .fullrun/more).
set -uo pipefail
ALIAS="$1"; BUDGET="${BUDGET_MIN:-320}"
W=.fullrun; mkdir -p $W; CACHE=$W/cache; OUT=$W/runs
PART="${PART:-1}"; rm -f $W/more
python -m logicxai status | grep -q '"MATCHES_FREEZE"' || { echo "freeze does not match"; exit 1; }
if python fullrun/gh_cache.py has "done-$ALIAS"; then echo skip > $W/status; echo "already done"; exit 0; fi
if [ "$PART" = 1 ]; then
# newest seed answers (collected outside Actions) may sit on the working branch
git fetch -q --depth 1 origin claude/project-thread-l0u4wo 2>/dev/null \
  && git checkout FETCH_HEAD -- fullrun/seed 2>/dev/null || true
python fullrun/gh_cache.py seed $CACHE --shard "$ALIAS"
ASSIST=$(python -c "import yaml; print(' '.join('cache-assist-' + a['alias'] for a in yaml.safe_load(open('configs/study.yaml'))['assistants']))")
python fullrun/gh_cache.py fetch cache-api $ASSIST "cache-$ALIAS" --into $CACHE \
  || { echo "could not restore the saved answers; stopping, so no turn redoes old work"; exit 1; }
fi
warm_benchmarks() {  # load the four benchmarks once (pinned revisions); the run then needs no Hugging Face access
  python - <<'PY'
import yaml
from logicxai.benchmarks import load_benchmark
c = yaml.safe_load(open("configs/study.yaml"))
for name, n in c["profiles"]["full"]["benchmarks"].items():
    print(name, len(load_benchmark(name, n, int(c["study"]["seed"]), c["benchmark_revisions"][name])))
PY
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
    EXTRA="--until-done --wait-minutes 30" ;;
  *)
    python fullrun/make_shard_config.py $W/shard.yaml --solvers "$ALIAS"
    # local shards never call an API: placeholder keys only let cached assistant replies be read
    # LOGICXAI_TIMEOUT: a CPU runner needs up to ~10 min for a long 'careful' answer of a 14B model; the
    # default 120 s wait would cut it off and the answer could never be collected (changes no request)
    export GROQ_API_KEY=cache-only GOOGLE_API_KEY=cache-only LOGICXAI_MAX_RETRIES=1 LOGICXAI_TIMEOUT=1800
    unset MISTRAL_API_KEY GROQ_API_KEY_2 GROQ_API_KEY_3 || true
    if [ "$PART" = 1 ]; then
    curl -fsSL https://ollama.com/download/ollama-linux-amd64.tar.zst | zstd -d | tar -x -C $HOME \
      --exclude='lib/ollama/cuda*' --exclude='lib/ollama/rocm*' --exclude='lib/ollama/vulkan*'
    (OLLAMA_KEEP_ALIVE=24h $HOME/bin/ollama serve > $W/ollama.log 2>&1 &); sleep 5
    TAG=$(python - "$ALIAS" <<'PY'
import sys, yaml
for s in yaml.safe_load(open("configs/study.yaml"))["solvers"]:
    if s["alias"] == sys.argv[1]:
        print(s["model_id"] if s["provider"] == "ollama" else s["fallback_model_id"])
PY
)
    $HOME/bin/ollama pull "$TAG" > /dev/null || { echo "ollama pull $TAG failed"; exit 1; }
    else  # part 2+: Ollama from part 1 normally still runs; start it again if not
      curl -fs http://127.0.0.1:11434/ > /dev/null || { (OLLAMA_KEEP_ALIVE=24h $HOME/bin/ollama serve >> $W/ollama.log 2>&1 &); sleep 5; }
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
timeout "${BUDGET}m" python -m logicxai run --profile full --config $W/shard.yaml --cache $CACHE --out $OUT   --run-id "$RUNID" $EXTRA
rc=$?
kill $MON 2>/dev/null; pkill -P $MON 2>/dev/null; pkill -f "sleep 600" 2>/dev/null   # its sleep would keep the log pipe open
after=$(find $CACHE -name '*.json' | wc -l)
echo "exit $rc; cache files $before -> $after"
tar -czf $W/cache.tgz -C $CACHE .
# summary for the job log (read-only): helper replies per helper AI, and every failed solver answer by
# cause, so a failure can be traced from the log alone (the run's own logs are only in the artifact)
python - $OUT <<'PY' || true
import collections, glob, json, sys
runs = sorted(glob.glob(sys.argv[1] + "/*/"))
if not runs:
    sys.exit()
run = runs[-1]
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
# done = finished cleanly, every assistant reply was available (no failed/deferred assistant rows)
# AND no solver answer failed (a failed answer is not cached, so it has to be asked again)
st=partial
if [ $rc -eq 0 ]; then
  python - $OUT <<'PY' && st=done
import glob, json, sys
run = sorted(glob.glob(sys.argv[1] + "/*/"))[-1]
m = json.load(open(run + "manifest.json"))
rows = [json.loads(l) for f in glob.glob(run + "assistant/*.jsonl") for l in open(f)]
miss = sum(1 for r in rows if not r["ok"] and (r.get("deferred") or any(str(x).startswith("api:") or "all routes failed" in str(x) for x in r.get("failures", []))))
err = (m.get("stages", {}).get("trials") or {}).get("api_errors", 0)
print("assistant rows:", len(rows), "not yet available:", miss, "| solver answers that failed:", err)
sys.exit(0 if rows and miss == 0 and err == 0 and m.get("status") != "paused_daily_limit" else 1)
PY
fi
echo $st > $W/status; echo "status: $st"
# another turn at once only if this one made progress or ran out of time (never spin on a stuck shard)
if [ "$st" = partial ] && { [ "$after" -gt "$before" ] || [ $rc -eq 124 ]; }; then echo yes > $W/chain; else echo no > $W/chain; fi
# a later part of the same job only when this part ran out of time
if [ "$st" = partial ] && [ $rc -eq 124 ]; then touch $W/more; fi
# assist-* shard: once every reply of its helper AI exists, print them once into this job's log (between
# markers, with their SHA-256) and keep them as artifact export-<shard>. Machines that cannot read Actions
# artifacts (the Kaggle GPU shard) get the identical replies from there.
if [[ "$ALIAS" == assist-* ]] && ! python fullrun/gh_cache.py has "export-$ALIAS"; then
  python - $OUT $CACHE $W/assist_export.tgz <<'PY'
import glob, hashlib, json, sys, tarfile, yaml
from pathlib import Path
out, cache, tgz = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
run = sorted(glob.glob(out + "/*/"))[-1]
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
