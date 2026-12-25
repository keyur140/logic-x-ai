# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""Keep the reproducibility metadata in step with the real files.

    python tools/update_repro.py           rewrite SHA256SUMS.txt and the generated part of REPRODUCE.md
    python tools/update_repro.py --check   change nothing; exit 1 if either is out of date (used by CI)

Both stop when requirements.lock does not hold a pin of requirements.txt.

The generated part of REPRODUCE.md (between the AUTO markers) lists the version, freeze hashes, seeds, decoding
settings, every model and every pinned dataset revision, read from freeze/FREEZE.json and configs/study.yaml.
SHA256SUMS.txt lists the SHA-256 of every file tracked by git, except itself. Lives outside the frozen folders,
so running it never changes the freeze status.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
BEGIN, END = "<!-- AUTO:BEGIN (tools/update_repro.py) -->", "<!-- AUTO:END -->"


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def tracked() -> list[str]:
    out = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    return sorted(f for f in out if f and f != "SHA256SUMS.txt" and (ROOT / f).is_file())


def sums_text() -> str:
    return "".join(f"{sha256(ROOT / f)}  {f}\n" for f in tracked())


def pins(name: str) -> list[str]:
    """The `package==version` entries of a requirements file."""
    lines = (ROOT / name).read_text(encoding="utf-8").splitlines()
    return [re.split(r"[ ;\\]", ln)[0] for ln in lines if re.match(r"[A-Za-z0-9]", ln)]


def lock_gaps() -> list[str]:
    def norm(pin: str) -> str:
        return re.sub(r"[-_.]+", "-", pin).lower()
    locked = {norm(p) for p in pins("requirements.lock")}
    return [p for p in pins("requirements.txt") if norm(p) not in locked]


def generated() -> str:
    cfg = yaml.safe_load((ROOT / "configs" / "study.yaml").read_text(encoding="utf-8"))
    fz_path = ROOT / "freeze" / "FREEZE.json"
    fz = json.loads(fz_path.read_text(encoding="utf-8"))
    st = cfg["study"]
    L = [BEGIN, "", "## Exact versions, hashes and settings (generated from the files; do not edit by hand)", "",
         "| | |", "|---|---|",
         f"| Package version | `{fz.get('version')}` |",
         f"| Freeze file `freeze/FREEZE.json` SHA-256 | `{sha256(fz_path)}` |",
         f"| Code SHA-256 (hash of all study file hashes) | `{fz.get('code_sha256', '')}` |",
         f"| Frozen (UTC) | {fz.get('frozen_utc')} |",
         f"| Registered seed (confirmatory items) | `{st['seed']}` |",
         f"| Development seed (pilot, tests, synthetic runs) | `{st['dev_seed']}` |",
         f"| Decoding | temperature 0, top-p 1, provider seed = run seed where accepted (`src/logicxai/llm.py`); max tokens per mode: {', '.join(f'{k} {v}' for k, v in st.get('max_tokens', {}).items())} |"]
    reg = ROOT / "freeze" / "FREEZE_v0.2.1_registered.json"
    if reg.exists():
        L.append(f"| Registered (v0.2.1) freeze SHA-256 | `{sha256(reg)}` |")
    regi = json.loads(reg.read_text(encoding="utf-8")).get("registered_items", {}) if reg.exists() else {}
    L += ["", "### Registered item sets (SHA-256)", "", "| Item family | SHA-256 | Same as registered v0.2.1 |", "|---|---|---|"]
    for k, v in sorted(fz.get("registered_items", {}).items()):
        L.append(f"| {k} | `{v}` | {'yes' if regi.get(k) == v else 'NO'} |")
    L += ["", "### Models", "",
          "Ollama models are pulled by tag; the exact weight digest of each is recorded in every run's "
          "`manifest.json` → `ollama_digests`. API models report their served version in `logs/llm_calls.jsonl`.", "",
          "| Role | Alias | Provider | Model ID | Ollama tag / fallback | Params (B) | Thinking |", "|---|---|---|---|---|---|---|"]
    for role, key in (("assistant", "assistants"), ("solver", "solvers")):
        for m in cfg.get(key, []):
            tag = m.get("ollama_tag") or m.get("fallback_model_id") or (m["model_id"] if m["provider"] == "ollama" else "")
            L.append(f"| {role} | {m['alias']} | {m['provider']} | `{m['model_id']}` | {('`'+tag+'`') if tag else ''} | "
                     f"{m.get('params_b', '')} | {'yes' if m.get('thinking') else ''} |")
    L += ["", "### Benchmark datasets (Hugging Face revisions, pinned)", "", "| Dataset | Revision |", "|---|---|"]
    for k, v in sorted(cfg.get("benchmark_revisions", {}).items()):
        L.append(f"| {k} | `{v}` |")
    L += ["", "### Python packages (exact pins from `requirements.txt`)", "", "```"]
    L += pins("requirements.txt")
    L += ["```", "", f"`requirements.lock` holds all {len(pins('requirements.lock'))} packages (these and the ones that they need) "
          "with the SHA-256 of every file.", "", END]
    return "\n".join(L)


def main(check: bool) -> int:
    if gaps := lock_gaps():
        print("requirements.lock misses " + ", ".join(gaps) + "  (make it again, its first lines say how)")
        return 1
    stale = []
    rp = ROOT / "REPRODUCE.md"
    text = rp.read_text(encoding="utf-8")
    i, j = text.index(BEGIN), text.index(END) + len(END)
    new_text = text[:i] + generated() + text[j:]
    if new_text != text:
        stale.append("REPRODUCE.md")
        if not check:
            rp.write_text(new_text, encoding="utf-8")
    sp = ROOT / "SHA256SUMS.txt"
    want = sums_text()
    if not sp.exists() or sp.read_text(encoding="utf-8") != want:
        stale.append("SHA256SUMS.txt")
        if not check:
            sp.write_text(want, encoding="utf-8")
    if check:
        print("STALE: " + ", ".join(stale) + "  (run: python tools/update_repro.py)" if stale else "Reproducibility metadata up to date.")
        return 1 if stale else 0
    print("Updated: " + (", ".join(stale) or "nothing (already up to date)"))
    return 0


if __name__ == "__main__":
    sys.exit(main("--check" in sys.argv))
