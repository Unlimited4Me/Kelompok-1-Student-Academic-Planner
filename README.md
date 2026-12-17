<div align="center">

<img src="docs/assets/pastel-banner.png" alt="Student Academic Planner | Your Academic Workspace | Pastel UI" width="100%">

**Plan your courses, manage your tasks, and keep track of campus life.**

Python 3.13 · CustomTkinter · SQLite · Windows desktop

[Download for Windows](https://github.com/Unlimited4Me/Kelompok-1-Student-Academic-Planner/releases) · [Screenshots](docs/screenshots/README.md) · [Quality assurance](docs/qa/VERIFICATION.md) · [Team contributions](docs/CONTRIBUTIONS.md)

</div>

## About the project

Student Academic Planner is a local desktop application developed by Group 01 for the Python Programming course at Universitas Internasional Batam (UIB). It brings academic planning, schedules, course-linked tasks, attendance and events together without requiring an online account or database server.

The Pastel UI revision introduces a coordinated rose, lavender, aqua, mint and peach palette, clearer navigation, more readable cards and refined attendance and timetable layouts. The final application source is based on commit `75b223b`. No separate Settings menu is part of the final scope.

## Application preview

| Dashboard | Course Management |
| :---: | :---: |
| ![Dashboard](docs/screenshots/01-dashboard.png) | ![Course Management](docs/screenshots/02-course-management.png) |
| **Weekly Schedule** | **Weekly Attendance** |
| ![Weekly schedule](docs/screenshots/07-schedule.png) | ![Weekly attendance and confirmation](docs/screenshots/10-weekly-attendance.png) |

Explore all [13 application screenshots](docs/screenshots/README.md), including course forms, task agenda, attendance history and event management.

## Features

| Workspace | What you can do |
| --- | --- |
| Dashboard | Review today's classes, upcoming course tasks and events. |
| Course Management | Create, modify and delete courses; manage multiple weekday schedules and course-linked tasks; review course attendance. |
| Event and Task Manager | Browse active tasks and events, and select dates in a read-only calendar overview. |
| Schedule | View the current week's read-only, time-positioned class timetable. |
| Attendance Management | Review the semester overview, confirm eligible attendance in Weekly Attendance, and inspect the read-only Attendance Log. |
| Event Management | Add, modify and delete official or personal events; set multi-day dates, times, locations and descriptions; filter events by category. |

### Academic rules

- Course codes are unique; credits must be positive whole numbers. Class times use HH:MM.
- Overlapping schedules and touching boundaries are rejected; the next schedule must start at least one minute later.
- Every task belongs to a course and inherits that course's priority. Task status can be changed, including reversing Completed. Deleting a course removes its linked schedules, tasks and attendance records.
- Present/Absent confirmation is final. A course with multiple meetings on one date shares one attendance record; confirmation is available only after all sessions for that course/date have ended.
- The default semester is 1 September 2026 through 31 January 2027. Weekly attendance navigation is limited to the configured semester.
- Course Attendance, Schedule, Event and Task Manager and Attendance Log are read-only views; changes originate in the corresponding management pages.

## Getting started on Windows

### Option A — Packaged application (recommended)

1. Open [GitHub Releases](https://github.com/Unlimited4Me/Kelompok-1-Student-Academic-Planner/releases) and select the release/version you intend to use. For the Pastel UI revision, look for `v1.1.0` after publication.
2. Download `StudentPlanner-Windows.zip` from its assets, not the GitHub-generated Source code ZIP.
3. Extract the entire archive to a writable folder. Open the `StudentPlanner` folder and keep the `_internal/` directory beside `StudentPlanner.exe`.
4. Double-click `StudentPlanner.exe`.

The packaged application is intended for Windows and does not require a separate Python installation. Do not run the executable directly inside the ZIP.

### Option B — Run from source

Install [Python 3.13](https://www.python.org/downloads/) with Tcl/Tk support and Git (or download the repository source ZIP). From PowerShell:

```powershell
git clone https://github.com/Unlimited4Me/Kelompok-1-Student-Academic-Planner.git
cd Kelompok-1-Student-Academic-Planner
python --version
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe src\main.py
```

If using a downloaded source ZIP, extract it and open PowerShell in the root instead of cloning. If `python` is unavailable but the Python launcher is installed, use `py -3.13 -m venv .venv`. The project interpreter is called directly, so activation is optional. Internet access is needed for the initial package download. Do not copy another computer's virtual environment.

### Quick demonstration

1. Add a course and at least one class schedule in Course Management.
2. Open **View Detail → Course Agenda**, add a task and change its status.
3. Inspect the corresponding task and class in Event and Task Manager and Schedule.
4. Review attendance in Attendance Management and confirm an eligible past meeting.
5. Add an event in Event Management, then inspect the Dashboard and calendar.
6. Close and reopen the application to check persistence.

## Technology and structure

The project uses Python 3.13, Tkinter, CustomTkinter, Pillow, tkcalendar and SQLite. PyInstaller packages the Windows application. Pinned package versions are in [requirements.txt](requirements.txt) and [requirements-build.txt](requirements-build.txt).

```text
StudentPlanner/
├── assets/                      # Project artwork and Windows icon
├── src/
│   ├── main.py                  # App shell, navigation and page registration
│   ├── db_manager.py            # SQLite storage, queries and transactions
│   ├── ui_helpers.py            # Shared UI components
│   ├── app_context.py           # Resource paths and scrollbar helper
│   └── pages/
│       ├── dashboard_page.py
│       ├── course_page.py
│       ├── task_overview_page.py
│       ├── schedule_page.py
│       ├── attendance_page.py
│       └── event_page.py
├── tests/
│   ├── test_academic.py          # Academic validation and recursion
│   ├── test_gui.py               # Automated widget and callback checks
│   └── acceptance_checklist.md   # Manual verification
├── docs/
│   ├── assets/
│   ├── screenshots/
│   ├── audit/
│   ├── qa/
│   └── CONTRIBUTIONS.md
├── test_regression.py            # Database regression checks
├── requirements.txt
├── requirements-build.txt
├── StudentPlanner.spec
└── build_windows.cmd
```

The UI passes user actions to page-specific callbacks. The database layer supplies centralized SQLite operations; read-only views retrieve related records from this shared source.

## Local data and compatibility

| Execution mode | Database location |
| --- | --- |
| Source | `src/database/student_planner.db` |
| Packaged Windows executable | `%LOCALAPPDATA%\StudentPlanner\database\student_planner.db` |

A fresh user starts with an automatically initialized database. Source and executable modes use separate locations. Replacing the executable folder normally preserves existing records in the same Windows user account. Back up the database before moving or modifying it. Never distribute a personal database or commit it to the repository.

Windows is the intended platform; other operating systems and display scales are not guaranteed. The app window has a minimum size of 1180 × 760 and some dense views may scroll as needed.

## Quality assurance

From the project root after installing dependencies:

```powershell
.\.venv\Scripts\python.exe -m compileall -q src tests test_regression.py
.\.venv\Scripts\python.exe test_regression.py
.\.venv\Scripts\python.exe tests\test_academic.py
.\.venv\Scripts\python.exe tests\test_gui.py
```

Expected suite output: five database tests, eight academic tests, and 30 substantive GUI checkpoints plus a final completion message. The GUI suite requires a desktop session and uses real widgets and scripted callbacks; do not interact with its windows while it runs. Automated tests use disposable databases.

See the [current verification record](docs/qa/VERIFICATION.md) for the evidence and limitations of the frozen source, [manual acceptance checklist](tests/acceptance_checklist.md) for hands-on coverage, and [historical audit workbook](docs/audit/30Nov%20--%202nd%20Audit-final.xlsx) for the earlier development record.

## Build the Windows executable

For maintainers with a working Windows Python 3.13 virtual environment:

```powershell
.\build_windows.cmd
```

The script checks the interpreter, installs build requirements, checks dependencies, runs the database regression tests, builds a one-folder distribution using `StudentPlanner.spec` and creates `dist/StudentPlanner-Windows.zip`. Run academic and GUI tests separately.

For a direct PyInstaller build:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm StudentPlanner.spec
```

Test the complete extracted ZIP on the target platform before publication; keep the `_internal/` directory. Upload the verified distribution to Releases, not to the source tree.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| `ModuleNotFoundError` | Install requirements using the project interpreter, then start with the same interpreter. |
| Tkinter unavailable | Try `python -m tkinter`; install Python with Tcl/Tk support if necessary. |
| Missing artwork | Retain `assets/` in the source project or the full packaged folder. |
| Empty course list | Expected for a fresh database. Create a course to begin. |
| Old records after rebuilding | The packaged executable uses the existing local user database. Use a separate test data directory for a fresh-user check. |
| Executable fails after copying | Extract/copy the complete one-folder distribution, including `_internal/`. Review warnings and test again before distributing. |

## Team and development

Developed by Group 01, Universitas Internasional Batam. See [team contributions](docs/CONTRIBUTIONS.md) for the six assigned roles, shared responsibilities and contribution history.

The application source is frozen at `75b223b` for the Pastel UI release candidate. Documentation-only finalization may add commits without changing the built application. Keep `.venv/`, databases, cache, build output and release ZIPs outside the tracked source tree.
