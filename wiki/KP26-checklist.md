# KP26 Method checklist: 19 of 20

*The [KP26 Method](https://github.com/keyur140/kp26-method) is the author's own way of working: research that anyone can check, not just trust. Its [checklist](https://github.com/keyur140/kp26-method/blob/main/CHECKLIST.md) has 20 points. A "yes" only counts with a pointer that anyone can open. Checked on 24 December 2026.*

**Score: 19 yes, 0 no, 1 waits for the results.**

| # | Point | | Where to see it |
|---|---|---|---|
| | 🧊 **Freeze** | | |
| 1 | The plan was written before the real data | ✅ | [`PREREGISTRATION.md`](https://github.com/keyur140/logic-x-ai/blob/main/preregistration/PREREGISTRATION.md), registered 27 Nov 2026. The final run started 15 Dec 2026 |
| 2 | A lock file holds the fingerprints of plan, settings and code, notices added files, and is also recorded outside this repository | ✅ | [`FREEZE.json`](https://github.com/keyur140/logic-x-ai/blob/main/freeze/FREEZE.json) (103 files, whole folders). Outside: [OSF](https://osf.io/6h89j/) for the registered version, [Zenodo](https://doi.org/10.5281/zenodo.25074008) for version 0.3.0 |
| 3 | A `status` command says `MATCHES_FREEZE` or lists what changed | ✅ | [`freeze.py`](https://github.com/keyur140/logic-x-ai/blob/v0.3.0/src/logicxai/freeze.py), command `python -m logicxai status` |
| 4 | The real run refuses to start when the freeze is broken | ✅ | [`runner.py`, line 127](https://github.com/keyur140/logic-x-ai/blob/v0.3.0/src/logicxai/runner.py#L127). Tested on every change: [repro-check](https://github.com/keyur140/logic-x-ai/actions/workflows/repro-check.yml) changes one file in a copy and expects `LOCKED` |
| 5 | The plan is registered in public with a date | ✅ | DOI [10.17605/OSF.IO/6H89J](https://doi.org/10.17605/OSF.IO/6H89J) |
| | 🎲 **Seeds** | | |
| 6 | One master seed, in the settings and in the registration | ✅ | `20261026`, [`study.yaml`, line 14](https://github.com/keyur140/logic-x-ai/blob/v0.3.0/configs/study.yaml#L14) |
| 7 | Every other seed comes from it by a written rule | ✅ | Set name + master seed, for example [`items.py`, line 86](https://github.com/keyur140/logic-x-ai/blob/v0.3.0/src/logicxai/items.py#L86) |
| 8 | Practice data has its own seed, and a check proves there is no overlap | ✅ | `7110526`, [line 15](https://github.com/keyur140/logic-x-ai/blob/v0.3.0/configs/study.yaml#L15); self-check C8 in every run |
| 9 | Runs save the seeds they used | ✅ | `manifest.json` of every run ([example](https://github.com/keyur140/logic-x-ai/blob/main/exploratory_synthetic/amplify_world/manifest.json)) |
| | 🔏 **Fingerprints** | | |
| 10 | Every file is in one checksum list | ✅ | [`SHA256SUMS.txt`](https://github.com/keyur140/logic-x-ai/blob/main/SHA256SUMS.txt) |
| 11 | An automatic check fails when a checksum is wrong | ✅ | [repro-check](https://github.com/keyur140/logic-x-ai/actions/workflows/repro-check.yml), on every change |
| 12 | Every run writes a manifest (settings, seeds, versions, machine) | ✅ | the same [example](https://github.com/keyur140/logic-x-ai/blob/main/exploratory_synthetic/amplify_world/manifest.json) |
| 13 | Every release is archived with its own DOI | ✅ | [10.5281/zenodo.25074008](https://doi.org/10.5281/zenodo.25074008) |
| | 🧮 **Code writes the numbers** | | |
| 14 | Every number in a report comes from code | ✅ | [`report.py`](https://github.com/keyur140/logic-x-ai/blob/v0.3.0/src/logicxai/report.py) |
| 15 | Every number is traced back to a saved result | ✅ | [`check_report.py`](https://github.com/keyur140/logic-x-ai/blob/main/tools/check_report.py) traces each number in a report. It runs on both example reports on every change, and it will run on the final report |
| | ✅ **Proof first** | | |
| 16 | A test with a known answer passes before real results count | ✅ | Gates G1 and G6 ([plan](https://github.com/keyur140/logic-x-ai/blob/main/preregistration/PREREGISTRATION.md), section 5.7), and the [made-up world with an effect](https://github.com/keyur140/logic-x-ai/tree/main/exploratory_synthetic/amplify_world) |
| 17 | A test without any effect finds nothing | ✅ | The [made-up world without an effect](https://github.com/keyur140/logic-x-ai/tree/main/exploratory_synthetic/null_world) and the [false-alarm rates](https://github.com/keyur140/logic-x-ai/tree/main/exploratory_synthetic/validation) |
| 18 | Automatic tests run on every change | ✅ | [tests](https://github.com/keyur140/logic-x-ai/actions/workflows/tests.yml), 45 of them |
| | 📢 **Report everything** | | |
| 19 | Decisions, deviations and issues are public | ✅ | [`DECISIONS.md`](https://github.com/keyur140/logic-x-ai/blob/main/DECISIONS.md), [`DEVIATIONS.md`](https://github.com/keyur140/logic-x-ai/blob/main/DEVIATIONS.md), [`ISSUES.md`](https://github.com/keyur140/logic-x-ai/blob/main/ISSUES.md) |
| 20 | Failed results are reported as clearly as good ones | ⏳ | Waits for the results. The report prints "Supported" and "Not supported" in the same table ([`report.py`, line 36](https://github.com/keyur140/logic-x-ai/blob/v0.3.0/src/logicxai/report.py#L36)) |
