"""Student Planner application controller — Member 1.
Page implementations live in src/pages; no GUI is created on import.
"""
from datetime import date, datetime
from tkinter import messagebox, TclError
from PIL import Image, ImageOps, ImageDraw
import customtkinter as ctk
import db_manager as db
import ui_helpers as ui
from app_context import PROJECT_DIR
from pages.course_page import render_course_page
from pages.attendance_page import register_attendance_pages, semester_bounds, scheduled_meetings
from pages.event_page import render_event_page
from pages.dashboard_page import DashboardPage
from pages.task_overview_page import render_task_overview
from pages.schedule_page import render_schedule_page

WEEKDAYS = db.WEEKDAYS

def title(parent, text, size=26):
    widget = ui.create_title(parent, text, size=size)
    widget.pack(anchor="w", padx=22, pady=(16, 4))
    return widget


def subtitle(parent, text):
    widget = ui.create_subtitle(parent, text)
    widget.pack(anchor="w", padx=22, pady=(0, 12))
    return widget


def card(parent, title_text=None):
    return ui.create_card(
        parent,
        title_text if title_text else None
    )


def scroll_page():
    return ui.create_scroll_page(content)


def fmt_date(value):
    try:
        return datetime.strptime(
            value,
            "%Y-%m-%d"
        ).strftime("%d %b %Y")
    except (ValueError, TypeError):
        return value or "-"


def date_input_ok(value):
    try:
        return date.fromisoformat(value).isoformat() == value
    except (ValueError, TypeError):
        return False


def time_input_ok(value, optional=False):
    if optional and not value:
        return True

    try:
        return datetime.strptime(value, "%H:%M").strftime("%H:%M") == value
    except (ValueError, TypeError):
        return False


def button(parent, text, command, width=110, **kwargs):
    style = kwargs.pop("style", "primary")

    return ui.create_button(
        parent,
        text,
        command,
        width=width,
        style=style,
        **kwargs
    )


def refresh():
    show_page(current_page["name"])


def page_header(parent, heading, desc=""):
    title(parent, heading)
    if desc:
        subtitle(parent, desc)


# ==================================================
def page_dashboard():
    DashboardPage(content)


# ==================================================
# COURSE MANAGEMENT
# ==================================================

def page_courses():
    context = {
        "ctk": ctk,
        "db": db,
        "messagebox": messagebox,
        "app": app,
        "WEEKDAYS": WEEKDAYS,
        "scroll_page": scroll_page,
        "page_header": page_header,
        "card": card,
        "button": button,
        "refresh": refresh,
        "fmt_date": fmt_date,
        "date_input_ok": date_input_ok,
        "time_input_ok": time_input_ok,
        "semester_bounds": lambda: semester_bounds(attendance_dependencies),
        "scheduled_meetings": lambda start, end: scheduled_meetings(start, end, attendance_dependencies),
        "show_page": show_page,
    }

    render_course_page(context)


# ==================================================
def page_task_overview():
    render_task_overview(content)


# ==================================================
# SCHEDULE
# ==================================================

def page_schedule():
    render_schedule_page(content, page_header)


# ==================================================
# EVENT MANAGEMENT
# ==================================================

def page_events():
    render_event_page(
        db=db,
        app=app,
        scroll_page=scroll_page,
        page_header=page_header,
        card=card,
        button=button,
        date_input_ok=date_input_ok,
        time_input_ok=time_input_ok,
        fmt_date=fmt_date,
        show_page=show_page,
    )


def show_page(name):
    if name not in PAGE_FUNCTIONS:
        return

    current_page["name"] = name
    active_menu = "Attendance Management" if name in ("Weekly Attendance", "Attendance Log") else name

    for widget in content.winfo_children():
        widget.destroy()

    for nav_name, nav_button in nav_buttons.items():
        nav_button.configure(
            text=f"{NAV_ICONS[nav_name]}    {nav_name}",
            fg_color=(
                "#d4c8ed"
                if nav_name == active_menu
                else "transparent"
            ),
            text_color=(
                "#2A2A2A"
                if nav_name == active_menu
                else ("#526174", "#CBD5E1")
            )
        )

    PAGE_FUNCTIONS[name]()


def create_app():
    """Initialize local storage and construct the GUI; caller starts the event loop."""
    global app, sidebar, content, nav_buttons, current_page
    global PAGE_FUNCTIONS, NAV_ICONS, attendance_dependencies
    db.init_db()
    appearance = "light"
    ui.apply_theme(appearance)


    # ==================================================
    # MAIN APPLICATION
    # ==================================================

    app = ctk.CTk()

    try:
        app.iconbitmap(str(PROJECT_DIR / "assets" / "student_planner.ico"))
    except TclError:
        pass  # The .ico format is not supported by all Tk platforms.

    app.title("Student Planner")
    app.geometry("1500x940")
    app.minsize(1180, 760)
    app.configure(fg_color=("#F3F5F8", "#0B1220"))

    sidebar = ctk.CTkFrame(
        app,
        width=280,
        corner_radius=0,
        fg_color="#FAF8F5",
        border_width=0
    )
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    content = ctk.CTkFrame(
        app,
        corner_radius=0,
        fg_color=("#F3F5F8", "#0B1220")
    )
    content.pack(side="right", fill="both", expand=True)

    nav_buttons = {}
    current_page = {"name": "Dashboard"}

    # Display-only circular treatment; original asset is never overwritten.
    brand_mark = ctk.CTkFrame(sidebar, width=100, height=100, corner_radius=50,
                              fg_color="#FFFFFF", border_width=2, border_color="#987331")
    brand_mark.pack(anchor="center", pady=(18, 8))
    brand_mark.pack_propagate(False)
    with Image.open(PROJECT_DIR / "assets" / "student_planner_icon.png.jpg") as source:
        fitted = ImageOps.contain(source.convert("RGBA"), (124, 124), Image.Resampling.LANCZOS)
        circular = Image.new("RGBA", (184, 184), "white")
        circular.alpha_composite(fitted, ((184-fitted.width)//2, (184-fitted.height)//2))
        mask = Image.new("L", (184, 184), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 183, 183), fill=255)
        circular.putalpha(mask)
    logo_image = ctk.CTkImage(light_image=circular, size=(92, 92))
    ctk.CTkLabel(brand_mark, text="", image=logo_image).place(relx=.5, rely=.5, anchor="center")

    ctk.CTkLabel(
        sidebar,
        text="Student Planner",
        font=("Segoe UI", 17, "bold"),
        text_color="#724F7B"
    ).pack(
        anchor="w",
        padx=18,
        pady=(0, 4)
    )

    ctk.CTkLabel(
        sidebar,
        text="YOUR ACADEMIC WORKSPACE",
        font=("Segoe UI", 11),
        text_color="#9C6998"
    ).pack(
        anchor="w",
        padx=18,
        pady=(0, 16)
    )

    ctk.CTkLabel(
        sidebar,
        text="WORKSPACE",
        font=("Segoe UI", 9, "bold"),
        text_color=("#7A8493", "#64748B")
    ).pack(
        anchor="w",
        padx=18,
        pady=(0, 10)
    )


    MENU = (
        "Dashboard",
        "Course Management",
        "Event and Task Manager",
        "Schedule",
        "Attendance Management",
        "Event Management",
    )


    PAGE_FUNCTIONS = {
        "Dashboard": page_dashboard,
        "Course Management": page_courses,
        "Event and Task Manager": page_task_overview,

        "Schedule": page_schedule,
        "Event Management": page_events,
    }


    NAV_ICONS = {
        "Dashboard": "▣",
        "Course Management": "▤",
        "Event and Task Manager": "◷",
        "Schedule": "▦",
        "Attendance Management": "◉",
        "Event Management": "▧",
    }


    attendance_dependencies = {
        "db": db,
        "ctk": ctk,
        "date": date,
        "datetime": datetime,
        "WEEKDAYS": WEEKDAYS,
        "scroll_page": scroll_page,
        "page_header": page_header,
        "card": card,
        "button": button,
        "fmt_date": fmt_date,
        "show_page": show_page
    }


    # ==================================================
    # REGISTER ATTENDANCE PAGES
    # ==================================================

    PAGE_FUNCTIONS.update(
        register_attendance_pages(
            attendance_dependencies
        )
    )


    # ==================================================
    # CREATE SIDEBAR BUTTONS
    # ==================================================

    for name in MENU:
        label = f"{NAV_ICONS[name]}    {name}"

        nav_button = ctk.CTkButton(
            sidebar,
            text=label,
            command=lambda n=name: show_page(n),
            anchor="w",
            height=48,
            width=240,
            corner_radius=10,
            font=("Segoe UI", 15, "bold"),
            fg_color="transparent",
            text_color=("#888A8C", "#CBD5E1"),
            hover_color="#C391BB"
        )

        nav_button.pack(
            fill="x",
            padx=12,
            pady=3
        )

        nav_buttons[name] = nav_button


    spacer = ctk.CTkFrame(
        sidebar,
        fg_color="transparent"
    )

    spacer.pack(
        fill="both",
        expand=True
    )

    ctk.CTkLabel(
        sidebar,
        text="STUDENT PLANNER  •  LOCAL",
        font=("Segoe UI", 9, "bold"),
        text_color=("#7A8493", "#64748B")
    ).pack(pady=20)


    show_page("Dashboard")
    return app


if __name__ == "__main__":
    create_app().mainloop()
