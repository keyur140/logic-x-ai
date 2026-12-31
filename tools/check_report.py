# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""Traces every number in a run's report back to a number the code computed (KP26 Method checklist, item 15).

    python tools/check_report.py RUN_DIR [RUN_DIR ...]

A number in reports/report.html or reports/data_card.md is traced when analysis/results.json or manifest.json holds
it, rounded to the decimals that the report shows (a whole number must be there exactly). Text that is copied from
those files (names, hashes, times) is matched as text. Labels such as H1, G5 or SHA-256 are not numbers. FIXED lists
the only numbers that belong to the report's own sentences. The report is written a moment before the run ends, so its
end time and duration may be a little smaller than the manifest's. Every number that can't be traced is printed, and
the exit code is then 1.
"""
from __future__ import annotations

import html
import json
import re
import sys
from datetime import datetime
from pathlib import Path

NUMBER = re.compile(r"(?<![\w.\-+−])[-+−]?\d[\d,]*(?:\.\d+)?(?:[eE][-+]?\d+)?(?![\w])")
FIXED = [r"\b1 SD\b", r"^[\s-]*[12]\)", r"versions up to 0\.2\.1", r"CC BY 4\.0"]


def values(x, numbers: set, texts: set) -> None:
    """All numbers and all texts anywhere in a JSON file. A number inside a text counts as text, but a text that is
    nothing but a number, such as PYTHONHASHSEED "0", counts as a number."""
    if isinstance(x, dict):
        for k, v in x.items():
            values(str(k), numbers, texts)
            values(v, numbers, texts)
    elif isinstance(x, list):
        for v in x:
            values(v, numbers, texts)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        numbers.add(float(x))
    elif isinstance(x, str) and NUMBER.fullmatch(x):
        numbers.add(float(x.replace(",", "").replace("−", "-")))
    elif isinstance(x, str):
        texts.add(x)


def plain(path: Path) -> str:
    t = path.read_text(encoding="utf-8")
    if path.suffix == ".html":
        t = re.sub(r"<(style|script|title)\b.*?</\1>", " ", t, flags=re.S)
        t = html.unescape(re.sub(r"<[^>]+>", "\n", t))
    return t


def untraced(text: str, numbers: set, texts: set) -> list[str]:
    for s in sorted((s for s in texts if re.search(r"\d", s)), key=len, reverse=True):
        for form in {s, json.dumps(s, ensure_ascii=True)[1:-1]}:   # the report prints some parts as JSON
            text = text.replace(form, " ")
    for f in FIXED:
        text = re.sub(f, " ", text, flags=re.M)
    bad = []
    for m in NUMBER.finditer(text):
        shown = m.group(0).replace(",", "").replace("−", "-")
        decimals = len(shown.split(".")[1]) if "." in shown and "e" not in shown.lower() else 0
        x = float(shown)
        if x not in numbers and not (decimals and any(round(v, decimals) == x for v in numbers)):
            bad.append(f"{m.group(0)}   in: ...{' '.join(text[max(0, m.start() - 50):m.end() + 25].split())}...")
    return bad


def drop_clock(text: str, manifest: dict, most: float = 600) -> str:
    """Removes the report's end time and duration when they are at most `most` seconds before the manifest's."""
    end = re.search(r'"finished_utc": "([^"]+)"', text)
    if end:
        early = datetime.fromisoformat(manifest["finished_utc"]) - datetime.fromisoformat(end.group(1))
        if 0 <= early.total_seconds() <= most:
            text = text.replace(end.group(0), " ")
    long = re.search(r'"duration_s": ([\d.]+)', text)
    if long and 0 <= manifest["duration_s"] - float(long.group(1)) <= most:
        text = text.replace(long.group(0), " ")
    return text


def check(run: Path) -> bool:
    numbers, texts, ok = set(), set(), True
    results, manifest = (json.loads((run / f).read_text(encoding="utf-8"))
                         for f in ("analysis/results.json", "manifest.json"))
    values([results, manifest], numbers, texts)
    for f in ("reports/report.html", "reports/data_card.md"):
        text = drop_clock(plain(run / f), manifest)
        bad = untraced(text, numbers, texts)
        print(f"{run / f}: " + (f"{len(bad)} numbers can't be traced" if bad else "every number is traced"))
        for b in bad:
            print("  ", b)
        ok &= not bad
    return ok


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    raise SystemExit(0 if all([check(Path(a)) for a in sys.argv[1:]]) else 1)
