# Logic x AI study (logicxai) — KP26 Research Lab
# Author: KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent)
# ORCID: https://orcid.org/0009-0008-5261-043X
# Affiliations: 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK;
#               2) Independent researcher
# Note: Conducted independently; not an official Brunel University London project.
# License: AGPL-3.0-only, or commercial licence (see COMMERCIAL.md). Docs, data and reports: CC BY 4.0.
#
# The same set-up on every computer: Python 3.12, as in the final run, and the packages of requirements.lock.
#
# Check the whole study, without internet, key or AI model (about 3 minutes):
#     docker build -t logic-x-ai .
#     docker run --rm --network none logic-x-ai
#
# Rerun it in small with made-up models, and keep the output in ./runs:
#     mkdir -p runs && docker run --rm --user "$(id -u)" -v "$PWD/runs:/app/runs" logic-x-ai \
#         python -m logicxai run --profile mock_quick
#
# Ask real models. The keys come from your .env file, the local models from Ollama on your own computer:
#     mkdir -p runs .cache && docker run --rm --user "$(id -u)" -v "$PWD/runs:/app/runs" -v "$PWD/.cache:/app/.cache" \
#         --env-file .env -e OLLAMA_BASE_URL=http://host.docker.internal:11434 \
#         --add-host host.docker.internal:host-gateway logic-x-ai python -m logicxai check
FROM python:3.12.16-slim-trixie@sha256:df5f432ededef71dda688441d1e57f631b2427541ac6cce5cf65da41745d3f76

ENV PYTHONPATH=/app/src PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg
WORKDIR /app
COPY requirements.lock .
RUN pip install --no-cache-dir --disable-pip-version-check --root-user-action=ignore --require-hashes -r requirements.lock
COPY . .

# The study runs as a normal user, who can write new outputs but cannot change a study file.
RUN useradd study && mkdir -p runs .cache && chmod 1777 runs .cache
ENV HOME=/tmp
USER study

CMD ["bash", "tools/check_all.sh"]
