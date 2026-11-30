"""
SQLite data layer for Student Planner.

Database location:
Source: src/database/student_planner.db
Windows release: %LOCALAPPDATA%/StudentPlanner/database/student_planner.db

Features:
- Internal semester configuration
- Course Management
- Course Schedules
- Task Management
- Event Management
- Attendance Management
- Non-destructive migration from older database schemas
"""

from pathlib import Path
from datetime import date, datetime, timedelta
import sqlite3
import os
import sys
from contextlib import contextmanager


# =========================================================
# DATABASE CONFIGURATION
# =========================================================

# db_manager.py berada di dalam folder src.
# Database disimpan di dalam folder src/database.
BASE_DIR = Path(__file__).resolve().parent

if getattr(sys, "frozen", False):
    # Keep user data outside the installed/bundled application resources.
    data_home = Path(os.environ.get("LOCALAPPDATA", str(Path.home())))
    DATABASE_DIR = data_home / "StudentPlanner" / "database"
else:
    DATABASE_DIR = BASE_DIR / "database"

DB_PATH = DATABASE_DIR / "student_planner.db"

WEEKDAYS = [
    "Monday",
    "Tuesday",
    "Wednesday",
    "Thursday",
    "Friday"
]


# =========================================================
# CONNECTION
# =========================================================

@contextmanager
def get_connection():
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=15)
    try:
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        with conn:
            yield conn
    finally:
        conn.close()


def _columns(conn, table):
    return {
        row["name"]
        for row in conn.execute(
            f"PRAGMA table_info({table})"
        )
    }


def _table_exists(conn, table):
    result = conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?",
        (table,)
    ).fetchone()

    return result is not None


def _add_column(conn, table, name, definition):
    if name not in _columns(conn, table):
        conn.execute(
            f"ALTER TABLE {table} ADD COLUMN {name} {definition}"
        )


def _normal_time(value):
    if not value:
        return ""

    value = str(value).strip().replace(".", ":")

    try:
        parts = value.split(":")

        return (
            f"{int(parts[0]):02d}:"
            f"{int(parts[1]):02d}"
        )

    except (ValueError, IndexError):
        return value


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

def init_db():

    with get_connection() as conn:

        # -------------------------------------------------
        # SETTINGS
        # -------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT NOT NULL
            )
        """)

        # -------------------------------------------------
        # COURSES
        # -------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS courses (
                course_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_name TEXT NOT NULL,
                course_code TEXT NOT NULL UNIQUE,
                credits INTEGER NOT NULL DEFAULT 0,
                lecturer TEXT DEFAULT '',
                description TEXT DEFAULT '',
                priority TEXT NOT NULL DEFAULT 'Medium',
                color TEXT NOT NULL DEFAULT '#5477D5',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Upgrade older courses table.

        course_migrations = [
            ("credits", "INTEGER NOT NULL DEFAULT 0"),
            ("lecturer", "TEXT DEFAULT ''"),
            ("description", "TEXT DEFAULT ''"),
            ("priority", "TEXT NOT NULL DEFAULT 'Medium'"),
            ("color", "TEXT NOT NULL DEFAULT '#5477D5'"),
            ("created_at", "TEXT")
        ]

        for name, definition in course_migrations:
            _add_column(
                conn,
                "courses",
                name,
                definition
            )

        # -------------------------------------------------
        # COURSE SCHEDULES
        # -------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS course_schedules (
                schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL
                    REFERENCES courses(course_id)
                    ON DELETE CASCADE,
                day TEXT NOT NULL,
                start_time TEXT NOT NULL,
                end_time TEXT NOT NULL,
                room TEXT DEFAULT ''
            )
        """)

        # -------------------------------------------------
        # TASKS
        # -------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER
                    REFERENCES courses(course_id)
                    ON DELETE SET NULL,
                title TEXT NOT NULL,
                description TEXT DEFAULT '',
                deadline_date TEXT NOT NULL,
                deadline_time TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Not Started',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                completed_at TEXT,
                legacy_course TEXT DEFAULT '',
                legacy_deadline TEXT DEFAULT '',
                legacy_priority TEXT DEFAULT ''
            )
        """)

        task_migrations = [
            (
                "course_id",
                "INTEGER REFERENCES courses(course_id) ON DELETE SET NULL"
            ),
            ("description", "TEXT DEFAULT ''"),
            ("deadline_date", "TEXT"),
            ("deadline_time", "TEXT DEFAULT ''"),
            ("status", "TEXT NOT NULL DEFAULT 'Not Started'"),
            ("created_at", "TEXT"),
            ("completed_at", "TEXT"),
            ("legacy_course", "TEXT DEFAULT ''"),
            ("legacy_deadline", "TEXT DEFAULT ''"),
            ("legacy_priority", "TEXT DEFAULT ''")
        ]

        for name, definition in task_migrations:
            _add_column(
                conn,
                "tasks",
                name,
                definition
            )

        # -------------------------------------------------
        # EVENTS
        # -------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS events (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT NOT NULL DEFAULT 'Personal',
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                start_time TEXT DEFAULT '',
                end_time TEXT DEFAULT '',
                location TEXT DEFAULT '',
                description TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        event_migrations = [
            ("category", "TEXT NOT NULL DEFAULT 'Personal'"),
            ("start_date", "TEXT"),
            ("end_date", "TEXT"),
            ("start_time", "TEXT DEFAULT ''"),
            ("end_time", "TEXT DEFAULT ''"),
            ("location", "TEXT DEFAULT ''"),
            ("description", "TEXT DEFAULT ''"),
            ("created_at", "TEXT")
        ]

        for name, definition in event_migrations:
            _add_column(
                conn,
                "events",
                name,
                definition
            )

        # -------------------------------------------------
        # ATTENDANCE
        # -------------------------------------------------

        conn.execute("""
            CREATE TABLE IF NOT EXISTS attendance (
                attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id INTEGER NOT NULL
                    REFERENCES courses(course_id)
                    ON DELETE CASCADE,
                meeting_date TEXT NOT NULL,
                meeting_number INTEGER,
                status TEXT NOT NULL DEFAULT 'Unconfirmed',
                notes TEXT DEFAULT '',
                UNIQUE(course_id, meeting_date)
            )
        """)

        # =================================================
        # MIGRATION: OLD APP SETTINGS
        # =================================================

        if _table_exists(conn, "app_settings"):

            old_columns = _columns(conn, "app_settings")

            if {
                "setting_key",
                "setting_value"
            }.issubset(old_columns):

                old_settings = conn.execute("""
                    SELECT setting_key, setting_value
                    FROM app_settings
                """).fetchall()

                for row in old_settings:
                    conn.execute("""
                        INSERT OR IGNORE INTO settings
                        (setting_key, setting_value)
                        VALUES (?, ?)
                    """, (
                        row["setting_key"],
                        row["setting_value"]
                    ))

        # =================================================
        # MIGRATION: OLD CLASS SCHEDULES
        # =================================================

        if _table_exists(conn, "class_schedules"):

            old_schedule_columns = _columns(
                conn,
                "class_schedules"
            )

            required_columns = {
                "course_name",
                "day_of_week",
                "start_time",
                "end_time",
                "room"
            }

            if required_columns.issubset(old_schedule_columns):

                old_schedules = conn.execute("""
                    SELECT course_name, day_of_week,
                           start_time, end_time, room
                    FROM class_schedules
                """).fetchall()

                for row in old_schedules:

                    name = (
                        row["course_name"] or "Imported Course"
                    ).strip()

                    if not name:
                        continue

                    course = conn.execute("""
                        SELECT course_id
                        FROM courses
                        WHERE lower(course_name) = lower(?)
                    """, (name,)).fetchone()

                    if course:
                        course_id = course["course_id"]

                    else:
                        base_code = (
                            "".join(
                                ch for ch in name.upper()
                                if ch.isalnum()
                            )[:8] or "LEGACY"
                        )

                        code = base_code
                        number = 1

                        while conn.execute("""
                            SELECT 1 FROM courses
                            WHERE course_code = ?
                        """, (code,)).fetchone():

                            number += 1
                            code = f"{base_code}{number}"

                        cursor = conn.execute("""
                            INSERT INTO courses (
                                course_name,
                                course_code,
                                priority
                            )
                            VALUES (?, ?, ?)
                        """, (
                            name,
                            code,
                            "Medium"
                        ))

                        course_id = cursor.lastrowid

                    day = row["day_of_week"] or "Monday"

                    if day not in WEEKDAYS:
                        continue

                    start = _normal_time(row["start_time"])
                    end = _normal_time(row["end_time"])

                    if not start or not end:
                        continue

                    exists = conn.execute("""
                        SELECT 1
                        FROM course_schedules
                        WHERE course_id = ?
                        AND day = ?
                        AND start_time = ?
                        AND end_time = ?
                    """, (
                        course_id,
                        day,
                        start,
                        end
                    )).fetchone()

                    if not exists:
                        conn.execute("""
                            INSERT INTO course_schedules (
                                course_id,
                                day,
                                start_time,
                                end_time,
                                room
                            )
                            VALUES (?, ?, ?, ?, ?)
                        """, (
                            course_id,
                            day,
                            start,
                            end,
                            row["room"] or ""
                        ))

        # =================================================
        # MIGRATION: OLD TASKS
        # =================================================

        task_columns = _columns(conn, "tasks")

        if "deadline" in task_columns:

            old_rows = conn.execute("""
                SELECT *
                FROM tasks
            """).fetchall()

            for row in old_rows:

                old_deadline = (
                    row["deadline"] or ""
                )

                old_course = (
                    row["course"] or ""
                    if "course" in task_columns
                    else ""
                )

                old_priority = (
                    row["priority"] or ""
                    if "priority" in task_columns
                    else ""
                )

                old_status = (
                    row["status"] or "Not Started"
                    if "status" in task_columns
                    else "Not Started"
                )

                if old_status == "Pending":
                    old_status = "Not Started"

                conn.execute("""
                    UPDATE tasks
                    SET deadline_date = CASE
                            WHEN deadline_date IS NULL
                                 OR deadline_date = ''
                            THEN ?
                            ELSE deadline_date
                        END,

                        legacy_course = CASE
                            WHEN legacy_course IS NULL
                                 OR legacy_course = ''
                            THEN ?
                            ELSE legacy_course
                        END,

                        legacy_deadline = CASE
                            WHEN legacy_deadline IS NULL
                                 OR legacy_deadline = ''
                            THEN ?
                            ELSE legacy_deadline
                        END,

                        legacy_priority = CASE
                            WHEN legacy_priority IS NULL
                                 OR legacy_priority = ''
                            THEN ?
                            ELSE legacy_priority
                        END,

                        course_id = COALESCE(
                            course_id,
                            (
                                SELECT course_id
                                FROM courses
                                WHERE lower(course_name) = lower(?)
                                LIMIT 1
                            )
                        ),

                        status = ?

                    WHERE task_id = ?
                """, (
                    old_deadline,
                    old_course,
                    old_deadline,
                    old_priority,
                    old_course,
                    old_status,
                    row["task_id"]
                ))

        # =================================================
        # MIGRATION: OLD EVENTS
        # =================================================

        event_columns = _columns(conn, "events")

        if "event_date" in event_columns:

            conn.execute("""
                UPDATE events

                SET start_date = COALESCE(
                    NULLIF(start_date, ''),
                    event_date
                ),

                end_date = COALESCE(
                    NULLIF(end_date, ''),
                    event_date
                )

                WHERE start_date IS NULL
                   OR start_date = ''
            """)

        conn.execute("""
            UPDATE events
            SET end_date = start_date
            WHERE end_date IS NULL
               OR end_date = ''
        """)

        # =================================================
        # DEFAULT SETTINGS
        # =================================================

        default_settings = [
            ("appearance_mode", "Dark"),
            ("semester_start", "2026-09-01"),
            ("semester_end", "2027-01-31")
        ]

        for key, value in default_settings:
            conn.execute("""
                INSERT OR IGNORE INTO settings
                (setting_key, setting_value)
                VALUES (?, ?)
            """, (key, value))

        # =================================================
        # INDEXES
        # =================================================

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_tasks_deadline
            ON tasks(deadline_date, deadline_time)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_events_dates
            ON events(start_date, end_date)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_attendance_date
            ON attendance(meeting_date)
        """)

        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_schedules_course
            ON course_schedules(course_id)
        """)


# =========================================================
# GENERAL DATABASE HELPERS
# =========================================================

def _rows(sql, params=()):

    with get_connection() as conn:

        result = conn.execute(
            sql,
            params
        ).fetchall()

        return [
            dict(row)
            for row in result
        ]


# =========================================================
# SETTINGS
# =========================================================

def get_setting(key, default=None):

    rows = _rows("""
        SELECT setting_value
        FROM settings
        WHERE setting_key = ?
    """, (key,))

    return (
        rows[0]["setting_value"]
        if rows
        else default
    )


def save_setting(key, value):

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO settings (
                setting_key,
                setting_value
            )
            VALUES (?, ?)

            ON CONFLICT(setting_key)
            DO UPDATE SET
                setting_value = excluded.setting_value
        """, (
            str(key),
            str(value)
        ))


# =========================================================
# COURSES
# =========================================================

def get_courses():

    return _rows("""
        SELECT *
        FROM courses
        ORDER BY course_name COLLATE NOCASE
    """)


def get_course(course_id):

    rows = _rows("""
        SELECT *
        FROM courses
        WHERE course_id = ?
    """, (course_id,))

    return rows[0] if rows else None


def get_course_schedules(course_id):

    return _rows("""
        SELECT *
        FROM course_schedules

        WHERE course_id = ?

        ORDER BY
            CASE day
                WHEN 'Monday' THEN 1
                WHEN 'Tuesday' THEN 2
                WHEN 'Wednesday' THEN 3
                WHEN 'Thursday' THEN 4
                WHEN 'Friday' THEN 5
            END,
            start_time
    """, (course_id,))


def get_all_course_schedules():

    return _rows("""
        SELECT
            cs.*,
            c.course_name,
            c.course_code,
            c.credits,
            c.lecturer,
            c.priority,
            c.color

        FROM course_schedules cs

        JOIN courses c
        ON c.course_id = cs.course_id

        ORDER BY
            CASE cs.day
                WHEN 'Monday' THEN 1
                WHEN 'Tuesday' THEN 2
                WHEN 'Wednesday' THEN 3
                WHEN 'Thursday' THEN 4
                WHEN 'Friday' THEN 5
            END,
            cs.start_time
    """)


def course_code_exists(code, exclude_id=None):

    sql = """
        SELECT 1
        FROM courses
        WHERE lower(course_code) = lower(?)
    """

    params = [code.strip()]

    if exclude_id is not None:
        sql += " AND course_id <> ?"
        params.append(exclude_id)

    return bool(
        _rows(
            sql + " LIMIT 1",
            tuple(params)
        )
    )


def course_schedule_conflicts(
    day,
    start,
    end,
    exclude_course_id=None
):

    sql = """
        SELECT
            c.course_name,
            cs.start_time,
            cs.end_time

        FROM course_schedules cs

        JOIN courses c
        ON c.course_id = cs.course_id

        WHERE cs.day = ?

        AND NOT (
            cs.end_time < ?
            OR cs.start_time > ?
        )
    """

    params = [
        day,
        start,
        end
    ]

    if exclude_course_id is not None:

        sql += " AND cs.course_id <> ?"
        params.append(exclude_course_id)

    return _rows(
        sql,
        tuple(params)
    )


def save_course(
    course_name,
    course_code,
    credits,
    lecturer,
    priority,
    schedules,
    description=""
):

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO courses (
                course_name,
                course_code,
                credits,
                lecturer,
                priority,
                description
            )

            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            course_name.strip(),
            course_code.strip(),
            int(credits),
            lecturer.strip(),
            priority,
            description.strip()
        ))

        course_id = cursor.lastrowid

        conn.executemany("""
            INSERT INTO course_schedules (
                course_id,
                day,
                start_time,
                end_time,
                room
            )

            VALUES (?, ?, ?, ?, ?)
        """, [
            (course_id, *schedule)
            for schedule in schedules
        ])

    return course_id


def update_course(
    course_id,
    course_name,
    course_code,
    credits,
    lecturer,
    priority,
    schedules,
    description=""
):

    with get_connection() as conn:

        conn.execute("""
            UPDATE courses

            SET
                course_name = ?,
                course_code = ?,
                credits = ?,
                lecturer = ?,
                priority = ?,
                description = ?

            WHERE course_id = ?
        """, (
            course_name.strip(),
            course_code.strip(),
            int(credits),
            lecturer.strip(),
            priority,
            description.strip(),
            course_id
        ))

        conn.execute("""
            DELETE FROM course_schedules
            WHERE course_id = ?
        """, (course_id,))

        conn.executemany("""
            INSERT INTO course_schedules (
                course_id,
                day,
                start_time,
                end_time,
                room
            )

            VALUES (?, ?, ?, ?, ?)
        """, [
            (course_id, *schedule)
            for schedule in schedules
        ])


def delete_course(course_id):

    with get_connection() as conn:
        # Delete related rows before the course. This also supports legacy
        # databases whose tasks foreign key uses ON DELETE SET NULL.
        for table in ("tasks", "attendance", "course_schedules"):
            conn.execute(f"DELETE FROM {table} WHERE course_id = ?", (course_id,))

        conn.execute("""
            DELETE FROM courses
            WHERE course_id = ?
        """, (course_id,))


# =========================================================
# TASKS
# =========================================================

def get_tasks():

    return _rows("""
        SELECT
            t.*,
            c.course_name,
            c.priority AS course_priority,
            c.course_code

        FROM tasks t

        LEFT JOIN courses c
        ON c.course_id = t.course_id

        ORDER BY
            t.deadline_date,
            t.deadline_time,
            t.task_id
    """)


def get_task(task_id):

    rows = _rows("""
        SELECT *
        FROM tasks
        WHERE task_id = ?
    """, (task_id,))

    return rows[0] if rows else None


def get_course_tasks(course_id):

    return _rows("""
        SELECT *
        FROM tasks

        WHERE course_id = ?

        ORDER BY deadline_date, deadline_time
    """, (course_id,))


def save_task(
    title,
    course_id,
    deadline_date,
    deadline_time="",
    description=""
):

    with get_connection() as conn:

        columns = _columns(conn, "tasks")

        data = {
            "title": title.strip(),
            "course_id": course_id,
            "deadline_date": deadline_date,
            "deadline_time": deadline_time,
            "description": description.strip(),
            "status": "Not Started"
        }

        # Support older databases that still have
        # required legacy columns.
        if "course" in columns:
            data["course"] = ""

        if "deadline" in columns:
            data["deadline"] = deadline_date

        if "priority" in columns:
            data["priority"] = "Medium"

        insert_columns = [
            column
            for column in data
            if column in columns
        ]

        placeholders = ", ".join(
            ["?"] * len(insert_columns)
        )

        column_names = ", ".join(insert_columns)

        values = [
            data[column]
            for column in insert_columns
        ]

        cursor = conn.execute(
            f"""
            INSERT INTO tasks ({column_names})
            VALUES ({placeholders})
            """,
            values
        )

        return cursor.lastrowid


def update_task(
    task_id,
    title,
    course_id,
    deadline_date,
    deadline_time="",
    description=""
):

    with get_connection() as conn:

        columns = _columns(conn, "tasks")

        data = {
            "title": title.strip(),
            "course_id": course_id,
            "deadline_date": deadline_date,
            "deadline_time": deadline_time,
            "description": description.strip()
        }

        if "deadline" in columns:
            data["deadline"] = deadline_date

        update_parts = [
            f"{column} = ?"
            for column in data
            if column in columns
        ]

        values = [
            data[column]
            for column in data
            if column in columns
        ]

        values.append(task_id)

        conn.execute(
            f"""
            UPDATE tasks
            SET {", ".join(update_parts)}
            WHERE task_id = ?
            """,
            values
        )


def update_task_status(task_id, status):

    completed = (
        datetime.now().isoformat(timespec="seconds")
        if status == "Completed"
        else None
    )

    with get_connection() as conn:

        conn.execute("""
            UPDATE tasks

            SET
                status = ?,
                completed_at = ?

            WHERE task_id = ?
        """, (
            status,
            completed,
            task_id
        ))


def delete_task(task_id):

    with get_connection() as conn:

        conn.execute("""
            DELETE FROM tasks
            WHERE task_id = ?
        """, (task_id,))


# =========================================================
# EVENTS
# =========================================================

def get_events():

    return _rows("""
        SELECT *
        FROM events
        ORDER BY start_date, start_time, title
    """)


def get_event(event_id):

    rows = _rows("""
        SELECT *
        FROM events
        WHERE event_id = ?
    """, (event_id,))

    return rows[0] if rows else None


def save_event(
    title,
    category,
    start_date,
    end_date,
    start_time="",
    end_time="",
    location="",
    description=""
):

    with get_connection() as conn:

        columns = _columns(conn, "events")

        data = {
            "title": title.strip(),
            "category": category,
            "start_date": start_date,
            "end_date": end_date,
            "start_time": start_time,
            "end_time": end_time,
            "location": location.strip(),
            "description": description.strip()
        }

        # Support older databases where event_date
        # is still a required column.
        if "event_date" in columns:
            data["event_date"] = start_date

        insert_columns = [
            column
            for column in data
            if column in columns
        ]

        placeholders = ", ".join(
            ["?"] * len(insert_columns)
        )

        column_names = ", ".join(insert_columns)

        values = [
            data[column]
            for column in insert_columns
        ]

        cursor = conn.execute(
            f"""
            INSERT INTO events ({column_names})
            VALUES ({placeholders})
            """,
            values
        )

        return cursor.lastrowid


def update_event(
    event_id,
    title,
    category,
    start_date,
    end_date,
    start_time="",
    end_time="",
    location="",
    description=""
):

    with get_connection() as conn:

        columns = _columns(conn, "events")

        data = {
            "title": title.strip(),
            "category": category,
            "start_date": start_date,
            "end_date": end_date,
            "start_time": start_time,
            "end_time": end_time,
            "location": location.strip(),
            "description": description.strip()
        }

        if "event_date" in columns:
            data["event_date"] = start_date

        update_parts = [
            f"{column} = ?"
            for column in data
            if column in columns
        ]

        values = [
            data[column]
            for column in data
            if column in columns
        ]

        values.append(event_id)

        conn.execute(
            f"""
            UPDATE events
            SET {", ".join(update_parts)}
            WHERE event_id = ?
            """,
            values
        )


def delete_event(event_id):

    with get_connection() as conn:

        conn.execute("""
            DELETE FROM events
            WHERE event_id = ?
        """, (event_id,))


def event_is_past(event):

    end_date = (
        event["end_date"]
        or event["start_date"]
    )

    end_time = (
        event["end_time"]
        or "23:59"
    )

    try:

        event_end = datetime.strptime(
            end_date + " " + end_time,
            "%Y-%m-%d %H:%M"
        )

        return event_end < datetime.now()

    except (ValueError, TypeError):

        return end_date < date.today().isoformat()


# =========================================================
# ATTENDANCE
# =========================================================

def get_attendance(course_id=None):

    if course_id is None:

        return _rows("""
            SELECT
                a.*,
                c.course_name,
                c.course_code

            FROM attendance a

            JOIN courses c
            ON c.course_id = a.course_id

            ORDER BY a.meeting_date DESC
        """)

    return _rows("""
        SELECT *
        FROM attendance

        WHERE course_id = ?

        ORDER BY meeting_date
    """, (course_id,))


def get_attendance_record(course_id, meeting_date):

    rows = _rows("""
        SELECT *
        FROM attendance

        WHERE course_id = ?
        AND meeting_date = ?
    """, (
        course_id,
        meeting_date
    ))

    return rows[0] if rows else None


def save_attendance(
    course_id,
    meeting_date,
    status,
    meeting_number=None,
    notes=""
):

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO attendance (
                course_id,
                meeting_date,
                status,
                meeting_number,
                notes
            )

            VALUES (?, ?, ?, ?, ?)

            ON CONFLICT(course_id, meeting_date)

            DO UPDATE SET
                status = excluded.status,
                meeting_number = excluded.meeting_number,
                notes = excluded.notes
        """, (
            course_id,
            meeting_date,
            status,
            meeting_number,
            notes
        ))


def get_course_attendance_summary(course_id):

    rows = _rows("""
        SELECT
            status,
            COUNT(*) AS n

        FROM attendance

        WHERE course_id = ?

        GROUP BY status
    """, (course_id,))

    result = {
        "present": 0,
        "absent": 0,
        "unconfirmed": 0
    }

    for row in rows:

        if row["status"] in ("Present", "Hadir"):
            result["present"] += row["n"]

        elif row["status"] in ("Absent", "Tidak Hadir"):
            result["absent"] += row["n"]

        else:
            result["unconfirmed"] += row["n"]

    return result


def get_pending_attendance():

    today = date.today()

    try:

        semester_start = date.fromisoformat(
            get_setting(
                "semester_start",
                "2026-09-01"
            )
        )

    except (ValueError, TypeError):

        semester_start = today - timedelta(days=180)

    pending = []

    for course in get_courses():

        schedules = get_course_schedules(
            course["course_id"]
        )

        for schedule in schedules:

            if schedule["day"] not in WEEKDAYS:
                continue

            weekday = WEEKDAYS.index(
                schedule["day"]
            )

            first = semester_start + timedelta(
                days=(
                    weekday - semester_start.weekday()
                ) % 7
            )

            current_date = first

            while current_date <= today:

                meeting_date = current_date.isoformat()

                try:

                    end_datetime = datetime.strptime(
                        meeting_date + " " + schedule["end_time"],
                        "%Y-%m-%d %H:%M"
                    )

                except (ValueError, TypeError):

                    current_date += timedelta(days=7)
                    continue

                if end_datetime < datetime.now():

                    record = get_attendance_record(
                        course["course_id"],
                        meeting_date
                    )

                    if (
                        not record
                        or record["status"] in (
                            "Unconfirmed",
                            "Belum dikonfirmasi"
                        )
                    ):

                        pending.append({
                            "course_id": course["course_id"],
                            "course_name": course["course_name"],
                            "date": meeting_date,
                            "day": schedule["day"],
                            "start_time": schedule["start_time"],
                            "end_time": schedule["end_time"],
                            "room": schedule["room"] or ""
                        })

                current_date += timedelta(days=7)

    return sorted(
        pending,
        key=lambda item: (
            item["date"],
            item["start_time"]
        ),
        reverse=True
    )


# =========================================================
# ATTENDANCE STATUS COUNTS
# =========================================================


def get_attendance_status_counts(meetings, records):
    """Return attendance totals for the supplied scheduled meetings.

    ``meetings`` use the keys ``course_id`` and ``date``; database
    attendance rows use ``course_id``, ``meeting_date`` and ``status``.
    Each course/date pair is counted once, matching the database unique key.
    """
    record_map = {
        (record["course_id"], record["meeting_date"]): record
        for record in records
    }

    present = 0
    absent = 0
    unconfirmed = 0

    # The attendance table is unique by course + date. Deduplicate meetings
    # on that same key so multiple same-course slots do not inflate totals.
    unique_meetings = {}
    for meeting in meetings:
        key = (meeting["course_id"], meeting["date"])
        unique_meetings.setdefault(key, meeting)

    for key in unique_meetings:
        record = record_map.get(key)
        if record is None:
            unconfirmed += 1
            continue

        status = str(record["status"]).strip().casefold()
        if status in ("present", "hadir"):
            present += 1
        elif status in ("absent", "tidak hadir"):
            absent += 1
        else:
            unconfirmed += 1

    return {
        "present": present,
        "absent": absent,
        "unconfirmed": unconfirmed,
        "total": len(unique_meetings),
    }


# Initialize explicitly from the application entry point or tests.
if __name__ == "__main__":
    init_db()
    print(f"Database location: {DB_PATH}")
