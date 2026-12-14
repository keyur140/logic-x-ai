# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""Merge the answers from a finished Kaggle shard kernel into the shared cache (deviation R1).

usage: python fullrun/kaggle_collect.py KERNEL_OUTPUT_DIR SHARED_CACHE_DIR
Unpacks every out/<group>/cache_new.tgz. An answer already in the shared cache is kept only if
it is byte-identical; a different answer under the same request hash is reported and not
overwritten (the first answer stays, which keeps the cache append-only).
"""
import sys, tarfile
from pathlib import Path

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
added = same = clash = 0
for tgz in sorted(src.rglob("cache_new.tgz")):
    with tarfile.open(tgz) as tf:
        for m in tf.getmembers():
            if not m.isfile() or not m.name.endswith(".json") or ".." in m.name or m.name.startswith("/"):
                continue
            data = tf.extractfile(m).read()
            out = dst / m.name
            if out.exists():
                if out.read_bytes() == data:
                    same += 1
                else:
                    clash += 1
                    print("CLASH (kept first):", m.name)
                continue
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(data)
            added += 1
print(f"added {added}, already there {same}, clashes {clash}")
