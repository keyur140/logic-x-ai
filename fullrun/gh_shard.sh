#!/usr/bin/env bash
# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
# One GitHub Actions job of the full run (deviation R1): fill the answer cache for one shard.
#   bash fullrun/gh_shard.sh ALIAS      ALIAS = a solver alias (Ollama on the runner's CPU) or "api"
# Restores the cache from the newest artifacts, runs until done or the time budget ends, then
# leaves .fullrun/cache.tgz (the whole cache) for upload. Writes .fullrun/status (done|partial).
set -uo pipefail
ALIAS="$1"; BUDGET="${BUDGET_MIN:-320}"
W=.fullrun; mkdir -p $W; CACHE=$W/cache; OUT=$W/runs
python -m logicxai status | grep -q '"MATCHES_FREEZE"' || { echo "freeze does not match"; exit 1; }
if python fullrun/gh_cache.py has "done-$ALIAS"; then echo skip > $W/status; echo "already done"; exit 0; fi
# newest seed answers (collected outside Actions, e.g. assistant replies) may sit on the working branch
git fetch -q --depth 1 origin claude/project-thread-l0u4wo 2>/dev/null \
  && git checkout FETCH_HEAD -- fullrun/seed 2>/dev/null || true
python fullrun/gh_cache.py seed $CACHE --shard "$ALIAS"
python fullrun/gh_cache.py fetch cache-api cache-$ALIAS --into $CACHE
if [ "$ALIAS" = api ]; then
  python fullrun/make_shard_config.py $W/shard.yaml --solvers allam-2-7b,gpt-oss-20b,qwen3.8-27b,gemma-4-26b
  EXTRA="--until-done --wait-minutes 30"
else
  python fullrun/make_shard_config.py $W/shard.yaml --solvers "$ALIAS"
  # local shards never call an API: placeholder keys only let cached assistant replies be read
  export GROQ_API_KEY=cache-only GOOGLE_API_KEY=cache-only LOGICXAI_MAX_RETRIES=1
  unset MISTRAL_API_KEY GROQ_API_KEY_2 GROQ_API_KEY_3 || true
  curl -fsSL https://ollama.com/download/ollama-linux-amd64.tar.zst | zstd -d | tar -x -C $HOME     --exclude='lib/ollama/cuda*' --exclude='lib/ollama/rocm*' --exclude='lib/ollama/vulkan*'
  (OLLAMA_KEEP_ALIVE=24h $HOME/bin/ollama serve > $W/ollama.log 2>&1 &); sleep 5
  TAG=$(python - "$ALIAS" <<'PY'
import sys, yaml
for s in yaml.safe_load(open("configs/study.yaml"))["solvers"]:
    if s["alias"] == sys.argv[1]:
        print(s["model_id"] if s["provider"] == "ollama" else s["fallback_model_id"])
PY
)
  $HOME/bin/ollama pull "$TAG" > /dev/null
  EXTRA=""
  # load the four benchmarks once (pinned revisions) so the run itself needs no network
  python - <<'PY'
import yaml
from logicxai.benchmarks import load_benchmark
c = yaml.safe_load(open("configs/study.yaml"))
for name, n in c["profiles"]["full"]["benchmarks"].items():
    print(name, len(load_benchmark(name, n, int(c["study"]["seed"]), c["benchmark_revisions"][name])))
PY
  export HF_HUB_OFFLINE=1 HF_DATASETS_OFFLINE=1
  # and no request can leave the runner: API hosts go to a dead proxy, Ollama stays local
  export HTTPS_PROXY=http://127.0.0.1:9 HTTP_PROXY=http://127.0.0.1:9 NO_PROXY=127.0.0.1,localhost
fi
before=$(find $CACHE -name '*.json' | wc -l)
timeout "${BUDGET}m" python -m logicxai run --profile full --config $W/shard.yaml --cache $CACHE --out $OUT   --run-id "fill-$ALIAS-${GITHUB_RUN_ID:-local}" $EXTRA
rc=$?
after=$(find $CACHE -name '*.json' | wc -l)
echo "exit $rc; cache files $before -> $after"
tar -czf $W/cache.tgz -C $CACHE .
# done = finished cleanly AND every assistant reply was available (no failed/deferred assistant rows)
st=partial
if [ $rc -eq 0 ]; then
  python - $OUT <<'PY' && st=done
import glob, json, sys
run = sorted(glob.glob(sys.argv[1] + "/*/"))[-1]
m = json.load(open(run + "manifest.json"))
rows = [json.loads(l) for f in glob.glob(run + "assistant/*.jsonl") for l in open(f)]
miss = sum(1 for r in rows if not r["ok"] and (r.get("deferred") or any(str(x).startswith("api:") or "all routes failed" in str(x) for x in r.get("failures", []))))
print("assistant rows:", len(rows), "not yet available:", miss)
sys.exit(0 if rows and miss == 0 and m.get("status") != "paused_daily_limit" else 1)
PY
fi
echo $st > $W/status; echo "status: $st"
# api shard: once every helper-AI reply exists, print them once into this job's log (between markers,
# with their SHA-256) and keep them as artifact assist-export. Machines that cannot read Actions
# artifacts (the Kaggle GPU shard) get the identical replies from there.
if [ "$ALIAS" = api ] && ! python fullrun/gh_cache.py has assist-export; then
  python - $OUT $CACHE $W/assist_export.tgz <<'PY'
import glob, hashlib, json, sys, tarfile, yaml
from pathlib import Path
out, cache, tgz = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
run = sorted(glob.glob(out + "/*/"))[-1]
rows = [json.loads(l) for f in glob.glob(run + "assistant/*.jsonl") for l in open(f)]
miss = sum(1 for r in rows if not r["ok"] and (r.get("deferred") or any(str(x).startswith("api:") or "all routes failed" in str(x) for x in r.get("failures", []))))
names = {a["alias"] for a in yaml.safe_load(open("configs/study.yaml"))["assistants"]}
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
    echo "=====ASSIST-EXPORT-BEGIN sha256=$(sha256sum $W/assist_export.tgz | cut -d' ' -f1)====="
    base64 -w 76 $W/assist_export.tgz
    echo "=====ASSIST-EXPORT-END====="
  fi
fi
exit 0
