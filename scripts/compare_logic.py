# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.

"""Show exactly what changed between two versions of the study files, with author/licence headers set aside.

Usage: python scripts/compare_logic.py <old version folder> <new version folder>

For every study file (the files hashed by `python -m logicxai freeze`) it removes the comment header block at
the top of the file (the lines naming the study, author, ORCID, affiliations, note and licence), compares the
rest line by line and prints every line that differs. Used for deviation D17: v0.2.1 -> v0.3.0 must differ only
in licence, publisher and version lines.
"""
from __future__ import annotations

import difflib
import hashlib
import re
import sys
from pathlib import Path

HEADER = re.compile(r"^\s*(#|REM|<!--|-->)?\s*(Logic x AI study \(logicxai\)|Author: KEYUR|ORCID: https://orcid|"
                    r"Affiliations: 1\)|2\) Independent researcher|Note: Conducted independently|License: )")


def body(path: Path) -> list[str]:
    lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    out, top = [], True
    for i, ln in enumerate(lines):
        if top and i < 14 and HEADER.match(ln):
            continue
        out.append(ln)
    while out and not out[0].strip():
        out.pop(0)
    return out


def study_files(root: Path) -> list[str]:
    sys.path.insert(0, str(root / "src"))
    from logicxai.freeze import study_files as sf  # noqa: E402
    return sorted(p.relative_to(root).as_posix() for p in sf(root))


def main(old: Path, new: Path) -> int:
    names = sorted(set(study_files(new)))
    same = changed = 0
    for n in names:
        a, b = old / n, new / n
        if not a.exists():
            print(f"NEW FILE   {n}"); changed += 1; continue
        if n.endswith((".png", ".pdf")):
            ha = hashlib.sha256(a.read_bytes()).hexdigest(); hb = hashlib.sha256(b.read_bytes()).hexdigest()
            if ha != hb: print(f"BINARY CHANGED {n}"); changed += 1
            else: same += 1
            continue
        da, db = body(a), body(b)
        if da == db:
            same += 1; continue
        changed += 1
        print(f"--- {n}")
        for d in difflib.unified_diff(da, db, lineterm="", n=0):
            if not d.startswith(("---", "+++")):
                print("   " + d)
    print(f"\n{same} files identical apart from headers; {changed} files with other differences (listed above).")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()))
