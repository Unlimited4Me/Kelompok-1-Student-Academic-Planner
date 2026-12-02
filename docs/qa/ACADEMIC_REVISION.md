# Expo academic revision — candidate v1.0.1

Baseline: `StudentPlanner_Modular_Refined_Source.zip` (29 November 2026). The team reported that the published source is unchanged; GitHub commit/checksum was not independently verified. This patch does not replace existing README, audit workbooks, contributions, screenshots, assets, database, or release files.

## Changes

| ID | File | Revision |
|---|---|---|
| ACA-01 | `src/pages/attendance_page.py` | Consolidate repeated Tkinter/Pillow imports at module level. Move other local imports in that module to the same import block. |
| ACA-02 | `src/pages/attendance_page.py` | Remove unused `ImageColor` import. |
| ACA-03 | `src/pages/course_page.py` | Add `count_remaining_tasks()` with recursive `count_range()` and use it in Course Agenda. Two base cases handle zero and one item; split ranges avoid linear recursion depth. Existing count semantics unchanged. `sum()` was simpler; recursion is included to demonstrate the assignment's required concept. |
| ACA-04 | `src/pages/course_page.py` | Convert SKS safely in `positive_credits()`. Keep positive whole-number rule (0 is rejected in this baseline). Catch non-convertible Unicode digits, such as ². Handle database errors in duplicate and schedule-conflict queries. |
| ACA-05 | `src/main.py`, `src/pages/course_page.py` | Enforce canonical YYYY-MM-DD and HH:MM formats using parse/format comparison and ASCII schedule pattern. Reject noncanonical inputs; no migration of existing records. |
| ACA-06 | `src/pages/event_page.py` | Handle database/OS/value errors when saving, updating, or deleting an event. Keep dialog open on save failure. |
| ACA-07 | `src/pages/course_page.py` | Handle status updates/deletes on failure; restore previous dropdown status. Separate course/task save error handling from refresh after successful save. |

No intentional changes to layout, feature set, database schema, schedule conflict rules or valid input behavior. The stricter handling of previously accepted noncanonical dates/times is intentional. This is a targeted audit revision, not certification that every possible exception or every course requirement has been addressed. Existing records with noncanonical dates/times may need manual correction when edited.

## Verification

- Python 3.13.5 (Linux): source/test compilation PASS.
- Existing database regression suite: 5/5 PASS on disposable databases.
- New academic unit suite: 8/8 PASS using temporary stubs for unavailable CustomTkinter and tkcalendar imports; actual Python validation/counting functions executed, no GUI widgets exercised. Stubs are not included in this patch.
- Full GUI suite: NOT RUN in the revision environment; GUI dependencies unavailable and package installation unsuccessful. Updated GUI tests cover malformed SKS/time and simulated task/event database failures. Windows execution required.
- Windows executable: NOT BUILT or tested for this revision. Prior release remains the stable baseline.

## Apply and verify (Windows PowerShell)

1. Preserve the stable project and release. Clone the published repository into a separate working folder (or back up the current working folder); create `fix/academic-cleanup` before making commits.
2. Extract the patch ZIP. Copy its `src`, `tests`, and `docs` folders into the project root, merging directories and replacing only the listed files. Do not delete or replace other directories. There are four modified source files, one modified GUI test, one new unit test, and this new QA document.
3. From the project root with the existing `.venv` and dependencies installed, run:

```powershell
.\.venv\Scripts\python.exe -m compileall -q src tests test_regression.py
.\.venv\Scripts\python.exe test_regression.py
.\.venv\Scripts\python.exe tests\test_academic.py
.\.venv\Scripts\python.exe tests\test_gui.py
```

Expect no compile output, `Ran 5 tests` / `OK`, `Ran 8 tests` / `OK`, and all GUI checkpoints PASS (31 printed checkpoints expected). Do not interact with GUI tests while they run. Tests use temporary DBs. Stop and investigate if any check fails. Record actual Windows results in this document before merging.

4. Check startup and all six menus manually with a disposable dataset; verify task count, course schedule boundaries and event CRUD. Review `git diff` (including tests and this document; new files appear in `git status`). Build and test the Windows executable from the verified branch, with the existing `build_windows.cmd` workflow; do not distribute unverified builds.
5. Commit and push to the branch, open a PR targeting `main`, and have the owner review before merging. Keep the original release. Tag/publish a new release only after verification and approval.

Suggested commit title: `fix: improve input validation and academic code quality`

Suggested PR title: `Academic code cleanup and expo readiness`

Suggested PR body: Consolidates attendance imports, removes an unused import, implements recursive Course Agenda task counting, strengthens SKS/date/time validation, and handles task/event database failures. Includes regression coverage. No intended GUI or schema changes. Windows validation: [fill in actual test results].
