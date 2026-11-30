# Code cleanup — modular source revision

Base: `StudentPlanner_Modular_Final_Candidate.zip` as supplied in the conversation. This is a new source candidate, not a Windows binary. Local changes made after that ZIP are not included unless they were already in that archive.

| File | Change | What is retained |
|---|---|---|
| `src/ui_helpers.py` | Remove obsolete translation map, state, widget monkey patches, unused UI helper aliases, date/schedule duplicates and unused constants | Active labels, cards, buttons, theme, scroll pages |
| `src/app_context.py` | Remove second translation engine and widget wrappers | Bundled/source asset path, scrollbar styling |
| `src/main.py` | Remove language startup, unused `clear_content`, duplicate appearance call, unused menu metadata and icon entries for Task Log, Attendance Log and Weekly Attendance. Use Event and Task Manager as the actual route name. | Six sidebar buttons, eight routes, active attendance highlight, app startup, logo, icon |
| `src/pages/course_page.py` | Remove translation calls/context entry and unused datetime alias | Existing course cards, popup layout, task/attendance behavior and validation |
| `src/pages/attendance_page.py` | Remove translation calls and unused local dependency bindings | Weekly Attendance, Attendance Log and original status wording, semester calculations, lock rules |
| `src/pages/event_page.py` | Remove translation call and unused time-options list | Current event card/filter UI, calendar, time picker and CRUD |
| `src/pages/dashboard_page.py` | Remove uncalled icon method, its constant/import, uncalled rendering wrapper, unused font constant and unused serif argument | Active Dashboard implementation and display/data logic |
| `src/pages/task_overview_page.py` | Remove dead Task Log route method and callback dependency; rename draft-related internal variables to active tasks; remove constant false branch | Active task/event panels, read-only behavior, calendar and daily items |
| `src/pages/schedule_page.py` | Reviewed; no code changes needed | Read-only weekly timetable |
| `src/db_manager.py` | Remove five functions with no references in the active source or tests: `_write`, `get_tasks_by_date`, `get_events_for_date`, `get_attendance_summary`, `get_study_streak_summary`; remove redundant schema lookup | Database schema, migrations, settings table for semester, foreign keys, transactions, BUG-01/02/03 fixes, import isolation |
| `tests/test_gui.py` | Extend assertions for obsolete language preference, native widget classes, six main menu icons and two subpages | Existing functional acceptance cases |
| `build_windows.cmd` | New helper for building the one-folder executable and zipping its entire directory on Windows | Existing PyInstaller spec and dependency pins |

The unused functions were identified from the supplied application and tests; no external clients of those private project APIs were supplied. Archived copies remain the appropriate place for previous versions. Migration SQL, attendance status compatibility, internal semester settings, and callback code are deliberately retained; they are not obsolete merely because the Settings screen was removed. Existing hardcoded UI text (including attendance status labels such as Hadir) is not translated or redesigned in this revision. No third-party dependency pins changed. This is targeted cleanup, not proof that every possible execution path or every UI pixel has been tested.

## Results for this revision

- Python source compilation: PASS.
- Linux database regression suite: 5/5 PASS, including rollback and connection closure.
- Linux/Xvfb GUI suite: 28 PASS checkpoints, including eight routes and new checks. Pure-Python GUI libraries were extracted from the supplied original archive for testing; Linux runtime dependencies were used. This is not a fresh Windows/PyPI install.
- Windows clean installation, manual visual acceptance, build helper, executable packaging and test on a PC without Python: pending. No Windows EXE was generated in this Linux environment.

For the exact logs see `regression-linux.txt` and `gui-acceptance.txt`. Prior Windows test evidence in `VERIFICATION.md` relates to the earlier candidate only. The team must complete screenshots, names/contribution evidence, Windows acceptance and release before lecturer handover.
