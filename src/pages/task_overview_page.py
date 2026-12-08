"""Event and Task Manager (read-only) — Member 5."""
import calendar
from datetime import date, timedelta, time as dtime
from tkinter import TclError
import customtkinter as ctk
import db_manager as db
from app_context import widen_scrollbar

REFRESH_MS = 30_000

# Pastel theme palette:
# F2C9D1 rose | CBC7D6 lavender | D0F2F2 aqua | F5F5F5 white-smoke
# F2ECD3 cream | F2DDBF peach | F5C1CE pink | D4EBD1 mint
PAGE_BG = ("#F5F5F5", "#182437")
CARD_BG = ("#FFFFFF", "#233249")
CARD_BORDER = ("#DDD9E5", "#41536D")
ITEM_BG = ("#FFFFFF", "#26364D")

TEXT_MAIN = ("#3F3A4A", "#F1F5F9")
TEXT_MUTED = ("#6E6879", "#CBD5E1")

ACCENT = "#F5C1CE"          # pastel fill (buttons, selected day)
ACCENT_HOVER = "#EFA9BB"
ACCENT_TEXT = "#7A3F52"     # text/icon colour on top of ACCENT

DAY_BG = ("#ECEAF2", "#344761")
DAY_FG = ("#3F3A4A", "#E2E8F0")
DAY_HOVER = ("#CBC7D6", "#45638A")

PANEL_AGENDA = ("#ECEAF2", "#CBC7D6", "#4F4A6A")
PANEL_EVENT = ("#FAF0E2", "#F2DDBF", "#7F5A1E")
PANEL_YOU = ("#FFFFFF", "#DDD9E5", "#7A3F52")

PRIORITY_COLORS = {
    "high": ("#F5C1CE", "#8E3A4F"),
    "tinggi": ("#F5C1CE", "#8E3A4F"),
    "medium": ("#F2DDBF", "#7F5A1E"),
    "sedang": ("#F2DDBF", "#7F5A1E"),
    "low": ("#D4EBD1", "#3F6B3A"),
    "rendah": ("#D4EBD1", "#3F6B3A")
}

CATEGORY_COLORS = {
    "Personal": ("#D4EBD1", "#3F6B3A"),
    "Official": ("#F2DDBF", "#7F5A1E")
}

TASK_PILL_COLOR = ("#D0F2F2", "#2F6F73")
DAY_HEADERS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


# ==================================================
# TASK OVERVIEW HELPER FUNCTIONS
# ==================================================

def parse_date(value):
    try:
        return date.fromisoformat(value)
    except (ValueError, TypeError):
        return None


def parse_hhmm(value):
    try:
        hour, minute = str(value).strip().replace(".", ":").split(":")[:2]
        return dtime(int(hour), int(minute))
    except (ValueError, TypeError):
        return None


def format_time12(value):
    t = parse_hhmm(value)

    if t is None:
        return "Time not set"

    return f"{t.hour % 12 or 12:02d}:{t.minute:02d} {'A.M' if t.hour < 12 else 'P.M'}"


def format_day(iso):
    d = parse_date(iso)

    if d is None:
        return iso or "-"

    return f"{d.day} {d.strftime('%B')} {d.year}"


def format_event_dates(event):
    start = event["start_date"]
    end = event["end_date"] or event["start_date"]

    if start == end:
        return format_day(start)

    return f"{format_day(start)} - {format_day(end)}"


def format_event_time(event):
    start = (event["start_time"] or "").strip()
    end = (event["end_time"] or "").strip()

    if parse_hhmm(start) is None:
        return None

    if parse_hhmm(end) is None:
        return format_time12(start)

    return f"{format_time12(start)} - {format_time12(end)}"


def priority_color(priority):
    return PRIORITY_COLORS.get(
        (priority or "").strip().lower()
    )


def category_name(event):
    return (
        "Personal"
        if "personal" in (event["category"] or "").lower()
        else "Official"
    )


def shift_month(first_of_month, delta):
    index = (
        first_of_month.year * 12
        + first_of_month.month - 1
        + delta
    )

    return date(
        index // 12,
        index % 12 + 1,
        1
    )


def clear_widget(widget):
    for child in widget.winfo_children():
        child.destroy()


def make_badge(parent, text, colors, width=84):
    bg, fg = colors

    return ctk.CTkLabel(
        parent,
        text=text,
        width=width,
        height=24,
        corner_radius=12,
        fg_color=bg,
        text_color=fg,
        font=("Segoe UI", 10, "bold")
    )


def make_panel(parent, title_text=None, warna=None):
    bg, border, title_color = warna or (
        CARD_BG,
        CARD_BORDER,
        TEXT_MAIN
    )

    frame = ctk.CTkFrame(
        parent,
        corner_radius=16,
        border_width=1,
        border_color=border,
        fg_color=bg
    )

    if title_text:
        ctk.CTkLabel(
            frame,
            text=title_text,
            font=("Segoe UI", 15, "bold"),
            text_color=title_color
        ).pack(
            anchor="w",
            padx=14,
            pady=(12, 6)
        )

    return frame


def make_scroll_list(panel):
    box = ctk.CTkScrollableFrame(
        panel,
        fg_color="transparent",
        scrollbar_button_color=("#CBC7D6", "#475569"),
        scrollbar_button_hover_color=("#B5AFC5", "#728CB0")
    )

    widen_scrollbar(box)
    box.pack(
        fill="both",
        expand=True,
        padx=4,
        pady=(0, 8)
    )

    return box


# ==================================================
# TASK OVERVIEW DATA
# ==================================================

class OverviewData:

    def __init__(self):
        self._tasks = db.get_tasks()
        self._events = db.get_events()

    def active_tasks(self):
        rows = [
            t for t in self._tasks
            if t["status"] != "Completed"
        ]

        rows.sort(
            key=lambda t: (
                t["deadline_date"] or "9999",
                t["deadline_time"] or "",
                t["task_id"]
            )
        )

        return rows

    def agenda_events(self):
        rows = [
            e for e in self._events
            if not db.event_is_past(e)
        ]

        rows.sort(
            key=lambda e: (
                e["start_date"],
                e["start_time"] or "",
                e["title"].lower()
            )
        )

        return rows

    def items_for_date(self, day):
        iso = day.isoformat()

        tasks = [
            t for t in self._tasks
            if t["deadline_date"] == iso
        ]

        tasks.sort(
            key=lambda t: (
                t["deadline_time"] or "",
                t["task_id"]
            )
        )

        events = [
            e for e in self._events
            if e["start_date"] <= iso <= (
                e["end_date"] or e["start_date"]
            )
        ]

        events.sort(
            key=lambda e: (
                e["start_time"] or "",
                e["title"].lower()
            )
        )

        return tasks, events

    def marked_days(self, year, month):
        first = date(year, month, 1)
        last = date(
            year,
            month,
            calendar.monthrange(year, month)[1]
        )

        marked = {}

        for t in self._tasks:
            d = parse_date(t["deadline_date"])

            if d and first <= d <= last:
                marked[d.day] = marked.get(d.day, 0) | 1

        for e in self._events:
            start = parse_date(e["start_date"])
            end = parse_date(e["end_date"]) or start

            if not start:
                continue

            current = max(start, first)
            stop = min(end, last)

            while current <= stop:
                marked[current.day] = marked.get(current.day, 0) | 2
                current += timedelta(days=1)

        return marked


# ==================================================
# TASK OVERVIEW CARD CLASSES
# ==================================================

class Card:

    def __init__(self, data):
        self._data = data

    def _make_box(self, parent):
        box = ctk.CTkFrame(
            parent,
            corner_radius=10,
            fg_color=ITEM_BG,
            border_width=1, border_color=CARD_BORDER
        )

        box.pack(
            fill="x",
            padx=6,
            pady=5
        )

        return box

    def _make_title_row(
        self,
        box,
        title_text,
        pill_text=None,
        pill_color=None,
        pill_width=84
    ):
        row = ctk.CTkFrame(
            box,
            fg_color="transparent"
        )

        row.pack(
            fill="x",
            padx=12,
            pady=(10, 2)
        )

        if pill_text and pill_color:
            make_badge(
                row,
                pill_text,
                pill_color,
                pill_width
            ).pack(
                side="right",
                padx=(8, 0)
            )

        ctk.CTkLabel(
            row,
            text=title_text,
            font=("Segoe UI", 13, "bold"),
            text_color=TEXT_MAIN,
            wraplength=210,
            justify="left",
            anchor="w"
        ).pack(
            side="left",
            fill="x",
            expand=True
        )

    def _make_line(self, box, text, last=False):
        ctk.CTkLabel(
            box,
            text=text,
            font=("Segoe UI", 12),
            text_color=TEXT_MUTED,
            wraplength=290,
            justify="left",
            anchor="w"
        ).pack(
            fill="x",
            padx=12,
            pady=(0, 10 if last else 0)
        )

    def build(self, parent):
        raise NotImplementedError(
            "each card class builds itself"
        )


class TaskCard(Card):

    def build(self, parent):
        t = self._data
        box = self._make_box(parent)

        self._make_title_row(
            box,
            t["title"],
            t.get("course_priority"),
            priority_color(t.get("course_priority")),
            70
        )

        self._make_line(
            box,
            t.get("course_name") or "No course"
        )

        self._make_line(
            box,
            f'{format_day(t["deadline_date"])}  •  {format_time12(t["deadline_time"])}',
            last=True
        )

        return box


class EventCard(Card):

    def build(self, parent):
        e = self._data
        box = self._make_box(parent)

        kind = category_name(e)

        self._make_title_row(
            box,
            e["title"],
            f"{kind} Event",
            CATEGORY_COLORS[kind],
            110
        )

        when = format_event_dates(e)
        time_text = format_event_time(e)

        self._make_line(
            box,
            when if not time_text else f"{when}  •  {time_text}",
            last=True
        )

        return box


class DailyTaskCard(TaskCard):

    def build(self, parent):
        t = self._data
        box = self._make_box(parent)

        self._make_title_row(
            box,
            t["title"],
            "Task",
            TASK_PILL_COLOR,
            60
        )

        detail = (
            f'{t.get("course_name") or "No course"}  •  '
            f'{format_time12(t["deadline_time"])}'
        )

        if t["status"] == "Completed":
            detail += "  •  Completed"

        self._make_line(
            box,
            detail,
            last=True
        )

        return box


class DailyEventCard(EventCard):

    def build(self, parent):
        e = self._data
        box = self._make_box(parent)

        kind = category_name(e)

        self._make_title_row(
            box,
            e["title"],
            f"{kind} Event",
            CATEGORY_COLORS[kind],
            110
        )

        parts = [
            format_event_time(e) or "Time not set"
        ]

        if e["location"]:
            parts.append(e["location"])

        self._make_line(
            box,
            "  •  ".join(parts),
            last=True
        )

        return box


# ==================================================
# TASK OVERVIEW CALENDAR
# ==================================================

class CalendarWidget:

    def __init__(self, parent, on_change):
        today = date.today()

        self._on_change = on_change
        self._month = today.replace(day=1)
        self._selected = today
        self._buttons = {}

        self._card = make_panel(parent)

        head = ctk.CTkFrame(
            self._card,
            fg_color="transparent"
        )

        head.pack(
            fill="x",
            padx=12,
            pady=(10, 4)
        )

        self._month_label = ctk.CTkLabel(
            head,
            text="",
            font=("Segoe UI", 16, "bold"),
            text_color=TEXT_MAIN
        )

        self._month_label.pack(side="left")

        ctk.CTkButton(
            head,
            text=">",
            width=36,
            height=30,
            corner_radius=8,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color=ACCENT_TEXT,
            command=self._go_next
        ).pack(
            side="right",
            padx=3
        )

        ctk.CTkButton(
            head,
            text="<",
            width=36,
            height=30,
            corner_radius=8,
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            text_color=ACCENT_TEXT,
            command=self._go_previous
        ).pack(
            side="right",
            padx=3
        )

        self._grid = ctk.CTkFrame(
            self._card,
            fg_color="transparent"
        )

        self._grid.pack(
            fill="x",
            padx=10,
            pady=(0, 10)
        )

        for c in range(7):
            self._grid.grid_columnconfigure(
                c,
                weight=1,
                uniform="day"
            )

            ctk.CTkLabel(
                self._grid,
                text=DAY_HEADERS[c],
                font=("Segoe UI", 11, "bold"),
                text_color=TEXT_MUTED
            ).grid(
                row=0,
                column=c,
                pady=(0, 4),
                sticky="ew"
            )

        legend = ctk.CTkFrame(self._card, fg_color="transparent")
        legend.pack(fill="x", padx=10, pady=(0, 8))
        ctk.CTkLabel(legend, text="T = Task", text_color="#4F4A6A", font=("Segoe UI", 11)).pack(side="left", padx=4)
        ctk.CTkLabel(legend, text="E = Event", text_color="#7F5A1E", font=("Segoe UI", 11)).pack(side="left", padx=4)

    def get_frame(self):
        return self._card

    def get_month(self):
        return self._month

    def get_selected(self):
        return self._selected

    def _go_previous(self):
        self._month = shift_month(self._month, -1)
        self._on_change()

    def _go_next(self):
        self._month = shift_month(self._month, 1)
        self._on_change()

    def _pick(self, day):
        old = self._selected
        self._selected = day

        for d in (old, day):
            if d in self._buttons:
                self._buttons[d].configure(
                    **self._style(d)
                )

        self._on_change()

    def _style(self, day):
        if day == self._selected:
            return dict(
                fg_color=ACCENT,
                text_color=ACCENT_TEXT,
                hover_color=ACCENT_HOVER,
                border_width=0
            )

        if day == date.today():
            return dict(
                fg_color=DAY_BG,
                text_color=DAY_FG,
                hover_color=DAY_HOVER,
                border_width=2,
                border_color="#C98494"
            )

        return dict(
            fg_color=DAY_BG,
            text_color=DAY_FG,
            hover_color=DAY_HOVER,
            border_width=0
        )

    def draw(self, marked):
        for button_widget in self._buttons.values():
            button_widget.destroy()

        self._buttons.clear()

        self._month_label.configure(
            text=self._month.strftime("%B %Y")
        )

        weeks = calendar.Calendar(
            firstweekday=0
        ).monthdayscalendar(
            self._month.year,
            self._month.month
        )

        for row, week in enumerate(weeks, start=1):
            for col, number in enumerate(week):
                if not number:
                    continue

                day = date(
                    self._month.year,
                    self._month.month,
                    number
                )

                kind = marked.get(number, 0)
                dot = {0: " ", 1: "T", 2: "E", 3: "T E"}[kind]
                style = self._style(day)
                if day != self._selected and kind:
                    style.update(fg_color={1:"#E3E1EB", 2:"#F8EBD8", 3:"#F2C9D1"}[kind], text_color={1:"#4F4A6A", 2:"#7F5A1E", 3:"#7A3F52"}[kind])

                day_button = ctk.CTkButton(
                    self._grid,
                    text=f"{number}\n{dot}",
                    width=28,
                    height=34,
                    corner_radius=8,
                    font=("Segoe UI", 11, "bold"),
                    command=lambda d=day: self._pick(d),
                    **style
                )

                day_button.grid(
                    row=row,
                    column=col,
                    padx=2,
                    pady=2,
                    sticky="ew"
                )

                self._buttons[day] = day_button


# ==================================================
# TASK OVERVIEW PAGE
# ==================================================

class TaskOverviewPage:

    def __init__(self, parent):
        self._seen = {}

        self._outer = ctk.CTkFrame(
            parent,
            fg_color=PAGE_BG,
            corner_radius=0
        )

        self._outer.pack(
            fill="both",
            expand=True
        )

        self._page = ctk.CTkFrame(
            self._outer,
            fg_color=PAGE_BG
        )

        self._page.pack(
            fill="both",
            expand=True,
            padx=24,
            pady=20
        )

        self._build_layout()
        self.refresh()

        self._page.after(
            REFRESH_MS,
            self._tick
        )

    def _build_layout(self):
        page = self._page

        page.grid_rowconfigure(1, weight=1)

        for c in range(3):
            page.grid_columnconfigure(
                c,
                weight=1,
                uniform="col"
            )

        header = ctk.CTkFrame(
            page,
            fg_color="transparent"
        )

        header.grid(
            row=0,
            column=0,
            columnspan=3,
            sticky="ew",
            pady=(0, 10)
        )

        ctk.CTkLabel(
            header,
            text="Event and Task Manager",
            font=("Segoe UI", 26, "bold"),
            text_color=TEXT_MAIN
        ).pack(
            side="left",
            padx=4
        )

        task_panel = make_panel(
            page,
            "Task",
            PANEL_AGENDA
        )

        task_panel.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=(0, 6)
        )

        self._task_count = make_badge(task_panel, "0 Active Tasks", ("#CBC7D6", "#4F4A6A"), 120)
        self._task_count.pack(anchor="w", padx=14, pady=(0, 8))
        self._task_list = make_scroll_list(
            task_panel
        )

        agenda_panel = make_panel(
            page,
            "Event",
            PANEL_EVENT
        )

        agenda_panel.grid(
            row=1,
            column=1,
            sticky="nsew",
            padx=6
        )

        self._event_count = make_badge(agenda_panel, "0 Active Events", ("#F2DDBF", "#7F5A1E"), 120)
        self._event_count.pack(anchor="w", padx=14, pady=(0, 8))
        self._agenda_list = make_scroll_list(
            agenda_panel
        )

        right = ctk.CTkFrame(
            page,
            fg_color="transparent"
        )

        right.grid(
            row=1,
            column=2,
            sticky="nsew",
            padx=(6, 0)
        )

        right.grid_rowconfigure(1, weight=1)
        right.grid_columnconfigure(0, weight=1)

        self._calendar = CalendarWidget(
            right,
            self.refresh
        )

        self._calendar.get_frame().grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(0, 10)
        )

        you_panel = make_panel(
            right,
            warna=PANEL_YOU
        )

        you_panel.grid(
            row=1,
            column=0,
            sticky="nsew"
        )

        self._you_head = ctk.CTkFrame(
            you_panel,
            fg_color="transparent"
        )

        self._you_head.pack(
            fill="x",
            padx=12,
            pady=(10, 0)
        )

        ctk.CTkLabel(
            you_panel,
            text="You Have",
            font=("Segoe UI", 15, "bold"),
            text_color=PANEL_YOU[2]
        ).pack(
            anchor="w",
            padx=14,
            pady=(6, 4)
        )

        self._you_list = make_scroll_list(
            you_panel
        )


    def _changed(self, key, value):
        if self._seen.get(key) == value:
            return False

        self._seen[key] = value
        return True

    def _show_cards(self, body, cards, empty_text):
        clear_widget(body)

        if not cards:
            ctk.CTkLabel(
                body,
                text=empty_text,
                text_color=TEXT_MUTED
            ).pack(
                anchor="w",
                padx=10,
                pady=8
            )

        for card_item in cards:
            card_item.build(body)

    def _fill_you_have(self, day, tasks, events):
        clear_widget(self._you_head)

        ctk.CTkLabel(
            self._you_head,
            text=f"{day.day:02d}",
            font=("Segoe UI", 30, "bold"),
            text_color=ACCENT_TEXT
        ).pack(
            side="left",
            padx=(4, 14)
        )

        info = ctk.CTkFrame(
            self._you_head,
            fg_color="transparent"
        )

        info.pack(side="left")

        ctk.CTkLabel(
            info,
            text=day.strftime("%A"),
            font=("Segoe UI", 15, "bold"),
            text_color=TEXT_MAIN,
            anchor="w"
        ).pack(anchor="w")

        ctk.CTkLabel(
            info,
            text=day.strftime("%B %Y"),
            font=("Segoe UI", 12),
            text_color=TEXT_MUTED,
            anchor="w"
        ).pack(anchor="w")

        cards = (
            [DailyTaskCard(t) for t in tasks]
            + [DailyEventCard(e) for e in events]
        )

        self._show_cards(
            self._you_list,
            cards,
            "No tasks or events on this date."
        )

    def refresh(self):
        data = OverviewData()

        month = self._calendar.get_month()
        selected = self._calendar.get_selected()

        marked = data.marked_days(
            month.year,
            month.month
        )

        if self._changed(
            "calendar",
            (month, date.today(), sorted(marked.items()) if isinstance(marked, dict) else sorted(marked))
        ):
            self._calendar.draw(marked)

        active_tasks = data.active_tasks()
        self._task_count.configure(text=f"{len(active_tasks)} Active Tasks")

        if self._changed("tasks", active_tasks):
            self._show_cards(
                self._task_list,
                [TaskCard(t) for t in active_tasks],
                "No upcoming tasks."
            )

        events = data.agenda_events()
        self._event_count.configure(text=f"{len(events)} Active Events")

        if self._changed("agendas", events):
            self._show_cards(
                self._agenda_list,
                [EventCard(e) for e in events],
                "No upcoming events."
            )

        day_tasks, day_events = data.items_for_date(
            selected
        )

        if self._changed(
            "you",
            (selected, day_tasks, day_events)
        ):
            self._fill_you_have(
                selected,
                day_tasks,
                day_events
            )

    def _tick(self):
        try:
            if not self._page.winfo_exists():
                return
        except TclError:
            return

        self._page.after(
            REFRESH_MS,
            self._tick
        )

        self.refresh()


def render_task_overview(parent):
    TaskOverviewPage(parent)
