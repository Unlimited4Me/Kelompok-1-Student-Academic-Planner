# Manual acceptance checklist — modular source candidate

Run on Windows from a newly extracted source archive. Use demo data only. Record actual outcomes; the checkboxes below intentionally remain unchecked because the modular version has not been manually tested on Windows.

## Setup
- [ ] Extract to a new writable folder; verify Python 3.13.x, then create `.venv` and install requirements.
- [ ] `pip check`: No broken requirements found.
- [ ] `test_regression.py`: 5 tests OK; no temporary database cleanup errors.
- [ ] `tests/test_gui.py`: automated GUI checks complete without exception.
- [ ] `src/main.py`: startup, empty database, logo, icon, no terminal error. Check layout at normal and laptop-size display/scaling.

## Course Management / Agenda
- [ ] Add course with positive whole-number SKS, unique code, lecturer, valid schedule and room. Invalid/blank values and duplicate code rejected.
- [ ] Add a second course on same day beginning exactly when the first ends: rejected; one minute later: accepted. Also test Modify Course.
- [ ] Add multiple schedules in one course; one card contains all schedules. Cards sort High → Medium → Low, three columns.
- [ ] View Detail opens the correct course; Modify Save returns to refreshed Overview; Cancel discards changes.
- [ ] Task Add/Edit/Delete and confirmation No/Yes work; task is always tied to the originating course.
- [ ] Completed tasks move below active tasks and retain status dropdown; reverse status and verify task count.
- [ ] Attendance summary appears in Course Attendance, not Overview; attendance is read-only there.
- [ ] Delete Course No leaves everything unchanged; Yes removes its active/completed tasks, schedules and attendance without deleting unrelated courses/events. Verify Dashboard, Schedule, Task Manager and Attendance after deletion.

## Other modules
- [ ] Dashboard displays current schedule, upcoming tasks/events; course priority and task deadlines order active tasks.
- [ ] Event and Task Manager is read-only with Task and Event panels; calendar date selection updates daily items.
- [ ] Schedule reflects course edits and deletes; not editable directly.
- [ ] Attendance Management, Weekly Attendance and Attendance Log open. Previous/Next/Today work; no-class days display correctly.
- [ ] A past unverified meeting can be confirmed Present/Absent; confirmation is locked, future classes cannot be confirmed; same-day multi-session rules apply.
- [ ] Event Add/Modify/Delete, filters, date/time pickers, and validation work; changes appear across pages.
- [ ] Settings and separate Task Log menus are absent.
- [ ] Close/reopen and verify persisted demo records; delete demo data only if needed.

## Release
- [ ] Complete contribution names/IDs (if required) and actual screenshots.
- [ ] Build with `StudentPlanner.spec` using `requirements-build.txt` on Windows.
- [ ] Extract and run the entire one-folder distribution on Windows without Python; confirm icons, calendar, navigation, CRUD and local DB persistence after reopening/replacing the build folder.
- [ ] Source repository does not track environments, caches, user DBs or generated binaries; lecturer invitation accepted; publish tested release ZIP separately.
