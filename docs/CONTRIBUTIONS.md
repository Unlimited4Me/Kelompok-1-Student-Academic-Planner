# Team contributions

**Student Academic Planner — Group 01, Universitas Internasional Batam**

> Kemampuan membaca, menulis, menelusuri, dan menjelaskan kode dibangun melalui percobaan kecil. — Kelompok 01

## Assigned responsibilities

The following roles describe the team's agreed module responsibilities. Git commit authorship and individual understanding should be verified separately; a merged contribution does not imply sole authorship of every line in a module.

| Member | Responsibility | Scope |
| --- | --- | --- |
| Fikry Aziz Gurusyi | Project Integration & Database | App controller, navigation, shared UI, centralized SQLite, integration tests and Windows packaging. Also assisted with the final dashboard/sidebar integration. |
| Petra Joe Salvador | Course Management & repository coordination | Course CRUD, schedule validation, course cards, Course Agenda, read-only course attendance, review/merge coordination and final release preparation. |
| Pandy Panggau | Attendance Management | Attendance overview, Weekly Attendance, Attendance Log, confirmation, status locking and attendance history. |
| Virli Zeikry | Event Management | Event CRUD, categories, date/time pickers, descriptions, input validation and final event UI integration. |
| Aisyah Thalita Risanti | Dashboard & Event and Task Manager | Dashboard, schedule/task/event summaries, read-only task/event calendar views; Pastel UI redesign contribution. |
| Wilsont Hiyanto | Schedule | Read-only weekly timetable, time positioning and class data synchronization; additional attendance UI polish integration in collaboration with the attendance owner. |

## Final integration record

The owner coordinated the Pastel UI integration through feature branches, pull-request reviews and merges to `main`. The frozen application baseline is [`75b223b`](https://github.com/Unlimited4Me/Kelompok-1-Student-Academic-Planner/commit/75b223b1dc36b87eb6e932d0a6aa2211ae04ceb0).

| Pull request | Integration scope | Evidence |
| --- | --- | --- |
| [#2](https://github.com/Unlimited4Me/Kelompok-1-Student-Academic-Planner/pull/2) | Pastel UI redesign | Earlier owner-reported merge. |
| [#3](https://github.com/Unlimited4Me/Kelompok-1-Student-Academic-Planner/pull/3) | Integrator final revisions | Earlier owner-reported merge. |
| [#4](https://github.com/Unlimited4Me/Kelompok-1-Student-Academic-Planner/pull/4) | Event UI polish | Merge `c01508c` in the supplied git log. |
| [#5](https://github.com/Unlimited4Me/Kelompok-1-Student-Academic-Planner/pull/5) | Course UI polish | Merge `3405144`, feature commit `16752dd`. |
| [#6](https://github.com/Unlimited4Me/Kelompok-1-Student-Academic-Planner/pull/6) | Attendance UI polish and weekly timetable | Merge `75b223b`, feature commit `ed8d7a0`. |

For exact author accounts, diff scope and timestamps, use the linked PRs and Git history. Role assignments, assisted changes, testing, reviews and integration work are distinct contributions; credit is not based on commit count alone.

## Team accountability

Each member is responsible for understanding their module's data flow, functions, dependencies, validation rules and failure cases. Technical explanations and demonstrations should identify any assistance received. An internal evaluation guide is maintained separately for the relevant members. Test and release evidence is tracked in [Verification](qa/VERIFICATION.md).
