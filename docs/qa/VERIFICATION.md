# Verification record — modular source candidate and cleanup revision

## Scope and provenance

Derived from the supplied `StudentPlanner_Clean_Source_Candidate.zip`, not from stale page-module backups. The user subsequently reported a Windows SQLite cleanup failure and a successful local `get_connection()` context-manager fix (three tests passed in 0.204 s). That fix has been reconstructed in this source. The user-edited local source and Excel were not supplied; other unreported local edits cannot be included.

## Changes

- Restore six actual page modules in `src/pages/` and explicit imports in `src/main.py`. The main file is now the shell and controller. `app_context.py` provides resource paths, translation, and shared helpers. Extract the effective integrated implementations, including the final dashboard data and task-manager definitions, rather than resurrecting stale duplicate code.
- Retain BUG-01 atomic related-data deletion (task, attendance, schedule, then course); BUG-02 inclusive schedule boundaries (touching rejected); BUG-03 connection closure on success and failure (transaction context + finally close).
- Keep course-specific task creation/editing, reversible Completed state, no Settings menu, and read-only Task Manager. Remove the dead Settings action in invalid semester handling; instruct user to contact maintainer instead. Existing semester dates/config remain unchanged.
- Initialize DB explicitly in `create_app()`. Importing database manager or main no longer initializes user data. Test database operations are isolated. Keep original source and bundled storage locations, relative asset handling, and the existing PyInstaller configuration.
- README, dependency instructions, contributions by original planned roles, QA checks, and screenshots guide are included. Actual team identity/commit evidence and screenshots must be completed by the team. No personal database, venv, cache, or build output is distributed.

## Evidence for the earlier modular revision and current cleanup

The code-cleanup revision subsequently removed translation and dead code. See [CODE_CLEANUP.md](CODE_CLEANUP.md) for the exact changes and current test results. The log files in this folder now record the cleanup revision, not the earlier modular snapshot.

| Test | Environment | Result |
|---|---|---|
| Python source compilation | Linux, Python 3.13 | PASS |
| `test_regression.py` | Linux, temporary database | 5/5 PASS |
| `tests/test_gui.py` | Linux/Xvfb 1600×1000, real Tk/CustomTkinter widgets and scripted callbacks, temporary demo database | PASS (28 checkpoints in cleanup revision) |
| Page navigation with demo data | Linux/Xvfb | 8/8 PASS |
| Windows clean install, visual/manual acceptance, packaging, executable without Python | Not available in this environment | PENDING |

The Linux GUI environment used the supplied archive's pure-Python GUI packages and available Linux runtime dependencies; it is not proof of a fresh Windows dependency download or a Windows executable. The provided GUI test invokes real widget callbacks and simulates message-box answers. It is not an exhaustive mouse/keyboard, timing, accessibility or layout test. See `regression-linux.txt`, `gui-acceptance.txt`, and `../../tests/acceptance_checklist.md`.

## Prior Windows evidence (different source revision)

Python 3.13.14 (Microsoft Store); `py` launcher unavailable, `python` command works. `.venv` created and all six pinned runtime packages installed from cache. `pip check` returned No broken requirements found. After the connection fix, the previous candidate reported 3/3 regression tests OK and application startup successful. Those are historical observations, not results of this exact modular revision.

## Remaining release gates

Fresh Windows environment and both suites; manual checklist; screenshots/team details; build and executable test on Windows without Python; GitHub publication and lecturer access. Keep the old project and local audit workbook as backups. Do not treat this candidate as a fully validated final release.
