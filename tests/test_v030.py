# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
"""v0.3.0 (deviation D17): licence headers everywhere, and no email except the lab address."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAB_EMAIL = "kp26.research.lab@gmail.com"
CODE_DIRS = ("src", "scripts", "tests", "docs", "configs", "preprint")
NEW_LICENSE = "License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0."


def _code_files():
    for d in CODE_DIRS:
        for p in (ROOT / d).rglob("*"):
            if p.suffix in (".py", ".yaml") and "__pycache__" not in p.parts:
                yield p
    for n in ("run.sh", "run.bat", ".env.example", "requirements.txt"):
        yield ROOT / n


def test_every_code_file_has_the_v030_header():
    missing = []
    for p in _code_files():
        head = "\n".join(p.read_text(encoding="utf-8").splitlines()[:10])
        if not ("KP26 Research Lab" in head and "KEYUR SHAILESHKUMAR PATEL" in head and NEW_LICENSE in head
                and "0009-0008-5261-043X" in head and "not an official Brunel University London project" in head):
            missing.append(str(p.relative_to(ROOT)))
    assert not missing, missing


def test_no_email_except_the_lab_address():
    pat = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
    bad = {}
    for p in ROOT.rglob("*"):
        if not p.is_file() or ".git" in p.parts or "__pycache__" in p.parts or ".cache" in p.parts \
                or "runs" in p.parts or p.suffix in (".pdf", ".png", ".zip", ".pyc"):
            continue
        found = {m for m in pat.findall(p.read_text(encoding="utf-8", errors="ignore")) if m != LAB_EMAIL}
        if found:
            bad[str(p.relative_to(ROOT))] = sorted(found)
    assert not bad, bad


def test_publisher_fields_and_version():
    from logicxai import PUBLISHER, __version__
    assert __version__ == "0.3.0"
    assert PUBLISHER["license_code"].startswith("AGPL-3.0-only")
    assert PUBLISHER["lab_contact"] == LAB_EMAIL
    assert "GNU AFFERO GENERAL PUBLIC LICENSE" in (ROOT / "LICENSE").read_text(encoding="utf-8")
