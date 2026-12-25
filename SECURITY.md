# Security policy

**Author:** KEYUR SHAILESHKUMAR PATEL, KP26 Research Lab (independent) · ORCID https://orcid.org/0009-0008-5261-043X
**Affiliations:** 1) MSc Artificial Intelligence student, Department of Computer Science, Brunel University London, UK; 2) Independent researcher
*Conducted independently; not an official Brunel University London project.*

## Report a problem privately

Write to **kp26.research.lab@gmail.com**, or use the "Report a vulnerability" button on this repository's
[Security page](https://github.com/keyur140/logic-x-ai/security). Please do not open a public issue for it. You will get a
reply within 14 days.

Good examples: a way to make the code print or save an API key, a key that you found anywhere in this repository or its
logs, unsafe loading of a downloaded file, or a dependency with a known vulnerability.

## What this code does

This is a research project. It sends puzzles to free AI services and to AI models on your own computer (Ollama), and
saves their answers. It handles no personal data.

- **Keys** are read only from your computer's environment or from `.env`, which git ignores. The logs and saved files hold
  the *name* of the key that was used, never the key itself. The jobs on GitHub use encrypted repository secrets.
- **Downloads** (the public question sets) are pinned to an exact version. Python packages are pinned in
  `requirements.txt`, and `requirements.lock` adds the SHA-256 of each one. The actions in `.github/workflows/` are pinned
  to an exact commit.

## Which version gets fixes

The newest release (now 0.3.0). The study code is frozen while the final run is going on. If a problem in a frozen file
puts someone's keys or computer at risk, it is fixed at once and logged as a deviation. Other fixes wait for the next
version.
