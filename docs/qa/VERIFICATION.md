# Pastel UI release verification

**Source baseline:** `75b223b1dc36b87eb6e932d0a6aa2211ae04ceb0` (main after PR #6).

**Target release:** `v1.1.0`.

**Record updated:** 18 December 2026.

This record consolidates the frozen-source review, the independent database run, the project owner's Windows testing, and the checksum of the intended release artifact. Earlier modular and academic revisions are retained as historical evidence.

## Final automated testing

| Suite | Result | Evidence |
| --- | --- | --- |
| Database regression | PASS — 5/5 | Reported by the owner after rerunning on Windows; independently reproduced on the frozen source in Linux. |
| Academic unit tests | PASS — 8/8 | Owner confirmed all eight passed on Windows. |
| Automated GUI acceptance | PASS — 30/30 | Owner confirmed all printed checks passed on Windows. The completion message is not counted as an additional checkpoint. |
| Python compilation | PASS | Owner confirmed quiet compilation completed with exit code `0`; independently completed on the frozen source in Linux. |
| Total automated checks | **43/43 PASS (owner-reported Windows results)** | Five database tests, eight academic tests and 30 substantive GUI checkpoints. Compilation is a separate check. |

The Windows results above are the owner's reported outcomes from the active project virtual environment, not an independently captured full Windows test log. The independent Linux run used Python 3.12.16 and only confirms compilation and database regression on the supplied source archive. The project targets Windows Python 3.13.

### Independent database run (18 December 2026)

```text
test_boundaries (__main__.RegressionTests.test_boundaries) ... ok
test_connection_closed (__main__.RegressionTests.test_connection_closed) ... ok
test_delete_course (__main__.RegressionTests.test_delete_course) ... ok
test_import_isolation (__main__.RegressionTests.test_import_isolation) ... ok
test_rollback (__main__.RegressionTests.test_rollback) ... ok

Ran 5 tests in 0.052s

OK
```

### Reproducing the automated checks

From the project root in Windows PowerShell, with dependencies installed:

```powershell
.\.venv\Scripts\python.exe -m compileall -q src tests test_regression.py
.\.venv\Scripts\python.exe test_regression.py
.\.venv\Scripts\python.exe tests\test_academic.py
.\.venv\Scripts\python.exe tests\test_gui.py
```

These suites use disposable test databases. Do not interact with the automated GUI test windows while they run.

## Windows executable acceptance

| Check | Result/status | Evidence and limitations |
| --- | --- | --- |
| Windows build | Successful, owner-reported | Final Pastel UI executable built and tested by the owner after integration. |
| Local executable launch and acceptance | PASS, owner-reported | Owner confirmed working application and completed the fresh-user acceptance checklist. |
| Isolated fresh-user acceptance | PASS, owner-reported | Owner ran the extracted ZIP with a temporary `LOCALAPPDATA` directory and reported that the acceptance checklist was complete, including persistence. Full item-by-item terminal/visual evidence was not supplied. |
| External Windows laptop | Launch and normal operation observed | Owner personally observed the final Pastel UI executable running on a teammate's Windows laptop. Python was installed. Exact Windows version and external persistence retest were not recorded; standalone use on a machine without Python was not independently verified. |
| Final application screenshots | COMPLETE — 13/13 | Captures supplied by the owner; the owner confirmed that the data shown is demo or publication-cleared. |

The external device observation establishes basic operation on another Windows laptop, not an exhaustive compatibility or Python-free installation test. This is a documented limitation rather than a claim that every environment has been validated.

## Release artifact integrity

| Field | Value |
| --- | --- |
| Intended release | `v1.1.0 — Pastel UI Release` |
| Local release archive | `dist/StudentPlanner-Windows.zip` |
| Algorithm | SHA-256 |
| Checksum source | Owner-supplied PowerShell `Get-FileHash` output, 18 December 2026 |
| SHA-256 | `1A81E786D3DD46AD9ADF4F87AA3A1EF112102FF870FC282661E884881F3562E4` |

Generate or verify the checksum:

```powershell
Get-FileHash .\dist\StudentPlanner-Windows.zip -Algorithm SHA256
```

The checksum identifies the current locally tested archive. Compare it with the downloaded GitHub release asset after publication. A match proves byte-for-byte identity, not functionality or authenticity by itself. If a different archive is rebuilt or distributed, record its own test results and checksum.

## Publication gates

- [x] Frozen source archive reviewed; the Git archive comment and owner terminal identified commit `75b223b`.
- [x] Windows automated results and local fresh-user acceptance reported and recorded.
- [x] External laptop observation recorded with its limitations.
- [x] Final screenshot set and documentation prepared.
- [x] SHA-256 recorded from the local release archive.
- [ ] Review the ZIP contents: `StudentPlanner.exe` and `_internal/` present; no user database, personal data or virtual environment included.
- [ ] Review and commit documentation only; verify source and build inputs still match `75b223b`.
- [ ] Merge approved documentation, recheck remote tags, publish `v1.1.0` from the finalized main commit and attach the tested ZIP.
- [ ] Download the published ZIP, compare its SHA-256 and check startup.

To check that a documentation revision has not changed the frozen application, tests or build inputs:

```powershell
git diff 75b223b HEAD -- src tests assets requirements.txt requirements-build.txt StudentPlanner.spec build_windows.cmd test_regression.py
```

After the documentation commit, empty output means there are no committed differences for those paths. Also inspect `git status -sb` for uncommitted or untracked files. The owner's earlier remote tag check listed `v1.0.0` and `v1.0.1` but not `v1.1.0`; recheck before creating the release.

## Historical evidence

- [Modular candidate verification](MODULAR_VERIFICATION_HISTORY.md) — earlier source only.
- [Code cleanup](CODE_CLEANUP.md) — earlier cleanup.
- [Academic revision](ACADEMIC_REVISION.md) — v1.0.1-era candidate, not the final Pastel UI revision.
- [Linux GUI log](gui-acceptance.txt) and [database log](regression-linux.txt) — historical runs.
- [Manual checklist](../../tests/acceptance_checklist.md) — reusable test coverage; its earlier unchecked boxes are not final test outcomes.
- [Second audit workbook](../audit/30Nov%20--%202nd%20Audit-final.xlsx) — historical development audit.

No application source, tests, personal database or build settings are altered by this documentation update.
