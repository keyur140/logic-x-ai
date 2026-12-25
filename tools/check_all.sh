#!/usr/bin/env bash
# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
#
# Every check that needs no internet, no key and no AI model, in one command (about 3 minutes):
#     bash tools/check_all.sh
# It stops at the first check that fails. The Dockerfile runs it by default.
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH=src MPLBACKEND=Agg

echo "1/4  Every file against its SHA-256"
if command -v sha256sum > /dev/null; then
  sha256sum -c --quiet SHA256SUMS.txt
else
  shasum -a 256 -c SHA256SUMS.txt > /dev/null    # Mac
fi
echo "     OK: $(wc -l < SHA256SUMS.txt) files are unchanged"

echo "2/4  The study against the frozen plan"
state=$(python -m logicxai status)
if ! grep -q '"MATCHES_FREEZE"' <<< "$state"; then
  echo "$state"; echo "FAILED: a study file is not the frozen one"; exit 1
fi
echo "     OK: MATCHES_FREEZE"

echo "3/4  Every number in the two example reports, traced back to the code"
python tools/check_report.py exploratory_synthetic/amplify_world exploratory_synthetic/null_world | sed 's/^/     /'

echo "4/4  The automatic tests (the slowest part)"
python -m pytest -q -p no:cacheprovider

echo "ALL CHECKS PASSED"
