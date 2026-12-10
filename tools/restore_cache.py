# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""Turn the archived raw replies (one JSON per line, OSF 10.17605/OSF.IO/8YVUZ) back into the reply cache.

    python tools/restore_cache.py pilot_raw_model_replies.jsonl [.cache/llm]

Each record is written to <cache>/<first 2 hex>/<request_sha256>.json, the layout `logicxai` reads, so a run with
the same profile answers every archived request from the cache instead of calling a model. Each record's text is
checked against its stored response_sha256 when present.
"""
import hashlib
import json
import sys
from pathlib import Path


def main(src: str, cache: str = ".cache/llm") -> int:
    root = Path(cache); n = bad = 0
    for line in open(src, encoding="utf-8"):
        rec = json.loads(line)
        h = rec["request_sha256"]
        want = rec.get("response_sha256")
        if want and hashlib.sha256(rec.get("text", "").encode("utf-8")).hexdigest() != want:
            bad += 1
            continue
        p = root / h[:2] / f"{h}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(rec, ensure_ascii=False, sort_keys=True), encoding="utf-8")
        n += 1
    print(f"restored {n} replies into {root}; {bad} skipped because the text did not match its SHA-256")
    return 1 if bad else 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    sys.exit(main(*sys.argv[1:3]))
