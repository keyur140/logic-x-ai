# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""Kaggle GPU kernel: fill the answer cache for one or two Ollama solvers (deviation R1).

Runs inside a Kaggle notebook (2 x T4 GPUs, internet on). Settings come from shard.json in the
attached input dataset: {"commit", "groups": [[alias, ...], [alias, ...]], "budget_hours"}.
Each group gets its own GPU and its own Ollama server, and runs the registered 'full' profile
from a shard config (fullrun/make_shard_config.py) over the attached cache. Placeholder API
keys let cached assistant replies be read; nothing is sent to any API. Output:
/kaggle/working/out/<group>/{cache.tgz, run folder}, then collected by fullrun/kaggle_collect.py.
"""
import glob, json, os, shutil, subprocess, sys, tarfile, time
from pathlib import Path

W = Path("/kaggle/working"); T = Path("/kaggle/tmp"); T.mkdir(exist_ok=True)
inp = Path(glob.glob("/kaggle/input/**/shard.json", recursive=True)[0]).parent
S = json.loads((inp / "shard.json").read_text())
deadline = time.time() + S.get("budget_hours", 11.2) * 3600

def install_ollama(dest="/kaggle/tmp/ollama"):
    """Install Ollama without root tools: download the official tarball, unpack with python-zstandard."""
    import tarfile, urllib.request
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "zstandard"], check=True)
    import zstandard
    os.makedirs(dest, exist_ok=True)
    with urllib.request.urlopen("https://ollama.com/download/ollama-linux-amd64.tar.zst") as r:
        tarfile.open(fileobj=zstandard.ZstdDecompressor().stream_reader(r), mode="r|").extractall(dest)
    os.environ["PATH"] = dest + "/bin:" + os.environ["PATH"]
    print(subprocess.run("ollama --version", shell=True, capture_output=True, text=True).stdout, flush=True)


def sh(c, **kw):
    print("$", c, flush=True)
    return subprocess.run(c, shell=True, check=True, **kw)

sh("nvidia-smi --query-gpu=name,memory.total --format=csv")
repo = T / "logic-x-ai"
sh(f"git clone -q https://github.com/keyur140/logic-x-ai {repo} && cd {repo} && git checkout -q {S['commit']}")
sh(f"pip install -q uv && uv venv -q {T}/venv && uv pip install -q --python {T}/venv/bin/python -r {repo}/requirements.txt -e {repo}")
py = f"{T}/venv/bin/python"
sh(f"cd {repo} && {py} -m logicxai status | grep '\"status\"'")
install_ollama()

base_cache = T / "base_cache"
for tgz in sorted(inp.glob("*.tgz")):
    with tarfile.open(tgz) as tf:
        tf.extractall(base_cache, filter="data")

procs = []
for gi, aliases in enumerate(S["groups"]):
    port = 11434 + gi
    env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(gi) if len(S["groups"]) > 1 else "0,1", OLLAMA_HOST=f"127.0.0.1:{port}",
               OLLAMA_MODELS=str(T / "models"), OLLAMA_KEEP_ALIVE="24h")
    subprocess.Popen("ollama serve", shell=True, env=env, stdout=open(W / f"serve{gi}.log", "w"),
                     stderr=subprocess.STDOUT)
    time.sleep(5)
    name = "+".join(aliases)
    gdir = W / "out" / name; gdir.mkdir(parents=True, exist_ok=True)
    cache = T / f"cache{gi}"
    shutil.copytree(base_cache, cache, dirs_exist_ok=True)
    cfgp = T / f"shard{gi}.yaml"
    sh(f"cd {repo} && {py} fullrun/make_shard_config.py {cfgp} --solvers {','.join(aliases)}")
    # LOGICXAI_TIMEOUT: a long 'careful' answer of a 24B model can take several minutes on a T4; the
    # default 120 s wait would cut it off (and retry it in vain). Changes no request.
    renv = dict(env, OLLAMA_BASE_URL=f"http://127.0.0.1:{port}", GROQ_API_KEY="cache-only",
                GOOGLE_API_KEY="cache-only", LOGICXAI_MAX_RETRIES="5", LOGICXAI_TIMEOUT="1800")
    renv.pop("MISTRAL_API_KEY", None)
    # pull the Ollama tags of this group (incl. Mistral fallbacks)
    import yaml
    cfg = yaml.safe_load(Path(cfgp).read_text())
    for s in cfg["solvers"]:
        if s["alias"] in aliases:
            tag = s["model_id"] if s["provider"] == "ollama" else s.get("fallback_model_id") or s.get("ollama_tag")
            sh(f"ollama pull {tag} > /dev/null", env=env)
    run_id = S.get("run_id_prefix", "fill") + "-" + name
    cmd = (f"cd {repo} && timeout {int(deadline - time.time() - 900)} {py} -m logicxai run --profile full "
           f"--config {cfgp} --cache {cache} --out {gdir}/runs --run-id {run_id}")
    print("$", cmd, flush=True)
    procs.append((gi, name, cache, gdir, subprocess.Popen(cmd, shell=True, env=renv,
                  stdout=open(gdir / "run_stdout.log", "w"), stderr=subprocess.STDOUT)))

while any(p.poll() is None for *_, p in procs):
    time.sleep(120)
    for gi, name, cache, gdir, p in procs:
        n = sum(1 for _ in cache.rglob("*.json"))
        print(time.strftime("%H:%M"), name, "cache files", n, flush=True)

for gi, name, cache, gdir, p in procs:
    (gdir / "exit_code.txt").write_text(str(p.returncode))
    # only the answers this shard added (the base cache came in as input)
    new = [f for f in cache.rglob("*.json") if not (base_cache / f.relative_to(cache)).exists()]
    with tarfile.open(gdir / "cache_new.tgz", "w:gz") as tf:
        for f in new:
            tf.add(f, arcname=str(f.relative_to(cache)))
    print(name, "exit", p.returncode, "new cache files", len(new), flush=True)
sh(f"ollama list > {W}/ollama_list.txt; cp {T}/../tmp/*.yaml {W}/out/ 2>/dev/null || true")
