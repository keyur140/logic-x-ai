# Contributing to Logic × AI

**Author:** KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent) · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

Thank you for helping. This is a **preregistered** study (OSF, DOI
[10.17605/OSF.IO/6H89J](https://doi.org/10.17605/OSF.IO/6H89J)) and its final run is going on now. So the rules are
stricter than in most open-source projects.

## What is frozen

[`freeze/FREEZE.json`](freeze/FREEZE.json) holds the SHA-256 of every study file: `README.md`, the other listed root
files, and everything in `src/`, `configs/`, `tests/`, `scripts/`, `preregistration/`, `docs/` and
`exploratory_synthetic/`. **A pull request that changes one of these files, or adds a file to one of these folders,
cannot be merged before the final run has ended.** The study code refuses to run when the freeze is broken. After the
run, such changes go into a new version and are logged in [`DEVIATIONS.md`](DEVIATIONS.md).

## Welcome now

- **Reproduction reports.** Did you run the checks, or a part of the study? Tell us what you got, also when it did not
  match ([form](https://github.com/keyur140/logic-x-ai/issues/new?template=reproduction.yml)).
- **Mistakes.** A wrong answer key, an unclear puzzle, a wrong fact on a page
  ([form](https://github.com/keyur140/logic-x-ai/issues/new?template=mistake.yml)).
- **Questions** ([form](https://github.com/keyur140/logic-x-ai/issues/new?template=question.yml)). The
  [FAQ](https://github.com/keyur140/logic-x-ai/wiki/FAQ) may already have the answer.
- **Fixes outside the frozen files:** `wiki/`, `site/`, `REPRODUCE.md`, `fullrun/`, `tools/`, `.github/`.

Please do not post scores of the 28 models on the registered questions while the final run is going on. The author does
not look at scores before the last answer is in, and this keeps it that way.

## How

1. Fork the repository, make a branch and change what you need.
2. Run the checks (Python 3.12 or newer):

   ```bash
   pip install -r requirements.txt && pip install -e .
   python -m logicxai status          # must say MATCHES_FREEZE
   python -m pytest -q                # 45 tests must pass
   git add -A && python tools/update_repro.py && git add -A    # writes the new SHA-256 list
   ```

3. Open a pull request and fill in the form. GitHub repeats these checks by itself.

## Licence of what you send

The code has two licences: AGPL-3.0-only, or a paid commercial licence. So code can only be taken in if you agree in
writing that the author may release it under both (see [`COMMERCIAL.md`](COMMERCIAL.md)). The pull request form has a box
for this. Text and data are CC BY 4.0. Please also follow the [code of conduct](CODE_OF_CONDUCT.md).
