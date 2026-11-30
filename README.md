# Student Academic Planner

A local desktop application for organizing university courses, class schedules, assignments, attendance, and events. Developed as a group project for the Python Programming course at Universitas Internasional Batam (UIB).

## Features

- **Dashboard** — overview of academic activities.
- **Course Management** — manage courses, class schedules, course tasks, and view attendance history.
- **Event and Task Manager** — view assignments and events in one place.
- **Schedule** — view weekly class schedules.
- **Attendance Management** — review weekly attendance and attendance history.
- **Event Management** — create and manage academic and personal events.

## Technology

Python 3.13, Tkinter, CustomTkinter, Pillow, tkcalendar, and SQLite. The app stores its records locally and does not require a separate database server.

## Application preview

| Dashboard | Course Management |
| --- | --- |
| ![Dashboard](docs/screenshots/01-dashboard.png) | ![Course Management](docs/screenshots/02-course-management.png) |
| **Weekly Schedule** | **Weekly Attendance** |
| ![Weekly Schedule](docs/screenshots/07-schedule.png) | ![Weekly Attendance](docs/screenshots/10-weekly-attendance.png) |

See the [complete screenshot collection](docs/screenshots/) for other application views.

## Getting started (Windows)

Choose the packaged Windows application for normal use, or run from source to inspect and develop the code.

### Option A — Run the Windows application

Once the Windows release is published, open the repository's **Releases** section and download `StudentPlanner-Windows.zip`.

1. Extract the entire ZIP file to a writable folder.
2. Open the extracted `StudentPlanner` folder and keep `_internal/` beside `StudentPlanner.exe`.
3. Double-click `StudentPlanner.exe`.

No separate Python installation is required for the packaged application. A first-time user starts with an empty academic dataset. Existing records are preserved when the application is reopened or replaced with a new build using the same storage location.

### Option B — Run from source

Install [Python 3.13](https://www.python.org/downloads/) with Tcl/Tk support (included by default in the standard Windows installer). Git is optional if you use GitHub's **Code → Download ZIP** instead of cloning.

1. Clone this repository or extract its downloaded ZIP file.
2. Open PowerShell in the project root (the folder containing `requirements.txt` and `src/`).
3. Check Python and create a fresh virtual environment (do not type the expected output):

   ```powershell
   python --version
   python -m venv .venv
   .\.venv\Scripts\python.exe --version
   ```

   Python 3.13.x is the target. If the `python` command is unavailable but the Python launcher is installed, use `py -3.13 --version` and `py -3.13 -m venv .venv` instead.

4. Install and check dependencies:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe -m pip check
   ```

   Expected: `No broken requirements found.`

5. Run the automated regression tests (see Regression checks below), then run the application:

   ```powershell
   .\.venv\Scripts\python.exe src\main.py
   ```

You do not need to activate the virtual environment with the commands above. Each command uses the project interpreter directly. Do not copy another computer’s `.venv`.

Internet access is required to install the packages for the first time. The application itself uses a local database. Windows is the intended submission platform; other operating systems are not guaranteed to work without adjustments.

## Project structure

```text
student-academic-planner/
├── assets/                     # Original artwork and Windows icon
├── src/
│   ├── main.py                 # Entry point, layout shell and navigation
│   ├── db_manager.py           # SQLite schema and operations
│   ├── ui_helpers.py           # Shared UI helpers
│   ├── app_context.py          # Resource paths and shared scrollbar styling
│   └── pages/
│       ├── __init__.py
│       ├── course_page.py       # Course management and course agenda
│       ├── attendance_page.py   # Attendance overview, weekly and log
│       ├── event_page.py        # Event management
│       ├── dashboard_page.py    # Dashboard
│       ├── task_overview_page.py # Read-only Event and Task Manager
│       └── schedule_page.py     # Weekly schedule
├── tests/
│   ├── test_gui.py             # Automated GUI callback checks
│   └── acceptance_checklist.md  # Manual Windows acceptance
├── docs/
│   ├── CONTRIBUTIONS.md
│   ├── screenshots/
│   └── qa/                     # Linux verification evidence and change record
├── .gitignore
├── README.md
├── requirements.txt
├── requirements-build.txt
├── StudentPlanner.spec
├── build_windows.cmd           # Windows build and ZIP helper
└── test_regression.py          # Automated database regression checks
```

## Local data storage

| Mode | Database location |
| --- | --- |
| Source code | `src/database/student_planner.db` |
| Windows executable | `%LOCALAPPDATA%\StudentPlanner\database\student_planner.db` |

The application creates its database automatically on first launch. The two modes use separate databases. Rebuilding or replacing the executable does not erase the existing Windows user's records. The repository and release must not include personal database files.

The default semester in the current source is 1 September 2026–31 January 2027; attendance views use that period.

## Quick demonstration

1. Open Course Management and add a course with at least one weekday schedule.
2. Open its View Detail panel and create a task in Course Agenda.
3. View the task in Event and Task Manager and the class in Schedule.
4. Open Attendance Management to review weekly attendance and attendance history.
5. Open Event Management to create an event.

## Troubleshooting

| Problem | Solution |
| --- | --- |
| `ModuleNotFoundError` | Run the dependency installation command above, then run the app using the same `.venv` interpreter. |
| `py` is not recognized | Install Python 3.13 or use `python` if it points to the correct installation. |
| Tkinter is unavailable | Check with `python -m tkinter` (or `py -3.13 -m tkinter`); install Python with Tcl/Tk support. |
| Missing icon or asset | Keep the `assets/` directory at the project root and retain its filenames. |
| Empty course list on first launch | Expected behavior. Add a course in Course Management. |
| Old records appear after rebuilding the EXE | Expected behavior on the same Windows account: the executable uses the existing database in `%LOCALAPPDATA%`. To simulate a new user, close the app and back up or rename its database folder before reopening. |
| EXE does not start after copying | Extract the entire release ZIP and keep the `_internal/` folder beside the executable. |

## Team contributions

See [Team Contributions](docs/CONTRIBUTIONS.md) for the six members' assigned responsibilities and job descriptions.

## Regression checks

```powershell
.\.venv\Scripts\python.exe test_regression.py
```

Expected: `Ran 5 tests` and `OK`. The suite checks schedule boundaries, cascade-like related deletion, transaction rollback, guaranteed connection closure, and import isolation.

To run automated GUI acceptance checks (a desktop session is required; the application windows will open and close automatically):

```powershell
.\.venv\Scripts\python.exe tests\test_gui.py
```

These tests use real widgets and callbacks with scripted confirmation responses, and both suites use disposable SQLite databases. Importing `db_manager` no longer initializes the main database. Do not run GUI tests while interacting with the test windows. The tests do not replace manual Windows visual, display scaling, or executable acceptance.

See the [manual acceptance checklist](tests/acceptance_checklist.md) for manual verification steps.

## Build the Windows executable (maintainers only)

From the project root on Windows, after the source installation steps:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm StudentPlanner.spec
```

Alternatively, after setup and GUI acceptance, run `.\build_windows.cmd` in PowerShell. This helper installs build dependencies, runs `pip check` and the regression suite, builds the one-folder release, and creates `dist/StudentPlanner-Windows.zip`. The helper has been successfully run on Windows by the project team.

Zip the **entire** `dist/StudentPlanner/` folder, including `_internal/`. Extract the ZIP before running `StudentPlanner.exe`. A separate Python installation is not required on the target PC. The packaged app creates its own local database in `%LOCALAPPDATA%/StudentPlanner/database/` (separate from the source development database). Do not include personal data in the release. Build and test on the intended Windows architecture before distributing any new build.

## Release verification

The following results were reported by the project team during final Windows validation (November 2026).

| Verification | Result |
| --- | --- |
| Clean environment and dependencies | PASS (7/7 reported checks) |
| Database regression suite | PASS (5/5 tests) |
| Automated GUI acceptance | PASS (28/28 checkpoints) |
| Windows executable build | SUCCESS |
| Local executable acceptance | PASS (8/8 checks) |
| Database persistence after restart and rebuild | PASS |
| Fresh-user database initialization | PASS |
| External Windows laptop test | PASS (reported by team) |

The external laptop's Python installation status has not been recorded. These are reported test results, not a guarantee of compatibility with every Windows system. Repeat relevant checks after source or packaging changes.

## Repository and distribution

Commit the source, assets, requirements, tests, spec and documentation. Never commit `.venv/`, `venv/`, `__pycache__/`, user databases, `build/`, `dist/`, or backup archives. Create a private GitHub repository unless the lecturer specifies otherwise, then invite collaborators. The `.gitignore` does not remove files already tracked by Git: inspect the staged changes before committing.

The source code is maintained as a modular Python project. The Windows distribution is prepared separately as `StudentPlanner-Windows.zip` and is intended for the repository's Releases section rather than the tracked source tree. Publication of the release is pending.
