"""Course Management — Member 2. Active integrated implementation."""
import re
import sqlite3
import tkinter as tk
import customtkinter as ctk
from PIL import Image, ImageDraw

def positive_credits(value):
    """Return a positive whole-number SKS, or None for invalid input."""
    try:
        if not value.isdigit():
            return None
        credits = int(value)
        return credits if credits > 0 else None
    except (AttributeError, TypeError, ValueError):
        return None


def count_remaining_tasks(tasks):
    """Count Not Started tasks recursively, without copying the task list."""
    def count_range(start, end):
        if start == end:  # Base case: empty range.
            return 0
        if end - start == 1:  # Base case: one task.
            return int(tasks[start]["status"] == "Not Started")
        middle = (start + end) // 2
        return count_range(start, middle) + count_range(middle, end)

    return count_range(0, len(tasks))


def _charcoal_course_card(parent, course, schedules, command):
    """Charcoal card with a soft corner light. Text remains native canvas text;
    only the actual View Detail button is interactive. Height follows content."""
    from PIL import ImageTk, ImageColor, ImageFilter
    from tkinter import font as tkfont
    import math

    import colorsys
    # Stable pastel accent per course (palette colours); priority remains a
    # separate semantic indicator.  accent_deep = same hue, a few tones darker.
    accents = ("#F2C9D1", "#CBC7D6", "#D0F2F2", "#D4EBD1", "#F2DDBF", "#F5C1CE")
    accent_hex = accents[(int(course["course_id"])-1) % len(accents)]
    accent = ImageColor.getrgb(accent_hex)
    _h, _l, _s = colorsys.rgb_to_hls(*(v/255 for v in accent))
    accent_deep = "#%02X%02X%02X" % tuple(round(v*255) for v in colorsys.hls_to_rgb(_h, max(0, _l-.14), _s))
    card_base = (251, 249, 250)          # near-white surface, "#FBF9FA"
    priority = (course["priority"] or "Medium").title()
    # (text/outline colour, pill background)
    badge_color, badge_bg = {"High": ("#8E3A4F", "#F5C1CE"),
                             "Medium": ("#7F5A1E", "#F2DDBF"),
                             "Low": ("#3F6B3A", "#D4EBD1")}.get(priority, ("#7F5A1E", "#F2DDBF"))
    cv = tk.Canvas(parent, width=1, height=185, bg="#FFFFFF", bd=0, highlightthickness=0)
    cv._course_card_id = course["course_id"]
    font_title = tkfont.Font(family="Segoe UI", size=12, weight="bold")
    font_info = tkfont.Font(family="Segoe UI", size=10)
    font_badge = tkfont.Font(family="Segoe UI", size=9, weight="bold")
    detail = ctk.CTkButton(cv, text="View Detail  →", command=command, width=112, height=31,
                           corner_radius=8, fg_color=accent_hex, hover_color=accent_deep,
                           bg_color="#FBF9FA", border_width=1, border_color=accent_deep,
                           text_color="#3F3A4A", font=("Segoe UI", 11, "bold"))
    cv._course_detail_button = detail
    cache = {"key": None, "photo": None}

    def surface(w, h):
        key = (w, h)
        if cache["key"] == key:
            return cache["photo"]
        # Low-resolution radial light upscaled for a smooth texture (no waves).
        sw, sh = 96, 64
        img = Image.new("RGB", (sw, sh)); pix = img.load()
        for y in range(sh):
            for x in range(sw):
                u, v = x/(sw-1), y/(sh-1)
                t = .85*math.exp(-((u-.97)**2/.20 + (v-.04)**2/.18))
                base = card_base
                pix[x,y] = tuple(round(base[k]*(1-t)+accent[k]*t) for k in range(3))
        S = 2; W,H = w*S,h*S
        bg = Image.new("RGBA", (W,H), "#FFFFFF")
        mask = Image.new("L", (W,H), 0)
        bounds = (2*S, 2*S, W-3*S, H-6*S)
        ImageDraw.Draw(mask).rounded_rectangle(bounds, radius=12*S, fill=255)
        shade = Image.new("L", (W,H), 0); shade.paste(mask, (0, 3*S))
        shade = shade.filter(ImageFilter.GaussianBlur(2*S)).point(lambda v: int(v*.20))
        shadow = Image.new("RGBA", (W,H), "#8F8A9E"); shadow.putalpha(shade); bg.alpha_composite(shadow)
        layer = img.resize((W,H), Image.Resampling.BICUBIC).convert("RGBA"); layer.putalpha(mask)
        bg.alpha_composite(layer)
        ImageDraw.Draw(bg).rounded_rectangle(bounds, radius=12*S, outline=accent_deep, width=2*S)
        cache["key"] = key
        cache["photo"] = ImageTk.PhotoImage(bg.resize((w,h), Image.Resampling.LANCZOS), master=cv)
        return cache["photo"]

    def draw(event=None):
        w = cv.winfo_width()
        if w < 80: return
        cv.delete("all")
        # Width-aware text layout; no ellipsis, including every schedule and room.
        pad = 15; right = w-pad; y = 13
        def line(text, x, y, width, font=font_info, color="#4F4A5C"):
            item = cv.create_text(x,y,text=str(text),anchor="nw",width=max(20,width),
                                  font=font,fill=color,justify="left")
            return cv.bbox(item)[3]+1
        badge = f"{priority} Priority"
        bw = font_badge.measure(badge)+16
        bx = right-bw
        r = 8; x0,x1,y0,y1 = bx+1,right-1,y+1,y+22
        cv.create_polygon(x0+r,y0,x0+r,y0,x1-r,y0,x1-r,y0,x1,y0,x1,y0+r,
                          x1,y1-r,x1,y1-r,x1,y1,x1-r,y1,x0+r,y1,x0+r,y1,
                          x0,y1,x0,y1-r,x0,y0+r,x0,y0+r,x0,y0,
                          smooth=True,splinesteps=12,fill=badge_bg,outline=badge_color,width=1)
        cv.create_text((bx+right)/2,y+11.5,text=badge,font=font_badge,fill=badge_color)
        # A generic book glyph is drawn locally: no course-specific asset needed.
        cv.create_rectangle(pad,y+1,pad+19,y+20,outline="#7A7488",width=1)
        cv.create_line(pad+9,y+4,pad+9,y+17,fill="#7A7488")
        cv.create_line(pad+3,y+5,pad+6,y+5,pad+9,y+8,pad+12,y+5,pad+16,y+5,fill="#7A7488")
        code_bottom = line(f'{course["course_code"]}  ·  {course["credits"]} SKS',pad+26,y+2,bx-pad-32,color="#6E6879")
        y=max(y+27,code_bottom+5)
        y=line(course["course_name"],pad,y,right-pad,font_title,"#3F3A4A")+8
        cv.create_oval(pad+3,y+1,pad+10,y+8,outline="#7A7488")
        cv.create_arc(pad,y+8,pad+13,y+18,start=0,extent=180,style="arc",outline="#7A7488")
        y=line(f'{"Lecturer"}: {course["lecturer"] or "-"}',pad+20,y,right-pad-20)+4
        for schedule in schedules:
            text=f'{schedule["day"]}  ·  {schedule["start_time"]}–{schedule["end_time"]}  ·  {schedule["room"]}'
            cv.create_rectangle(pad,y+3,pad+13,y+15,outline="#7A7488")
            cv.create_line(pad,y+7,pad+13,y+7,fill="#7A7488")
            cv.create_line(pad+3,y+1,pad+3,y+5,fill="#7A7488")
            cv.create_line(pad+10,y+1,pad+10,y+5,fill="#7A7488")
            y=line(text,pad+20,y,right-pad-20)+3
        if not schedules: y=line("No schedule",pad,y,right-pad)+3
        # Same minimum height; row height can grow for long names or multi-schedules.
        bh = max(31,detail.winfo_reqheight()); bw = max(112,detail.winfo_reqwidth())
        desired = max(174,y+bh+19)
        if int(cv.cget("height")) != desired: cv.configure(height=desired)
        h=max(desired,cv.winfo_height())
        photo=surface(w,h)
        item=cv.create_image(0,0,anchor="nw",image=photo); cv.tag_lower(item)
        cv.create_window(right,h-13,anchor="se",window=detail,width=bw,height=bh)
        cv._course_content_bottom=y
        cv._course_desired_height=desired
    cv.bind("<Configure>",draw)
    return cv


def render_course_page(context):
    ctk = context["ctk"]
    db = context["db"]
    messagebox = context["messagebox"]
    app = context["app"]
    weekdays = context["WEEKDAYS"]
    scroll_page = context["scroll_page"]
    page_header = context["page_header"]
    card = context["card"]
    button = context["button"]
    refresh = context["refresh"]
    fmt_date = context["fmt_date"]
    date_input_ok = context["date_input_ok"]
    time_input_ok = context["time_input_ok"]
    semester_bounds = context["semester_bounds"]
    scheduled_meetings = context["scheduled_meetings"]
    show_page = context.get("show_page")

    p = scroll_page()
    page_header(p, "Course Management", "Manage your courses, class schedules, course tasks, and attendance history.")

    priority_order = {"High": 0, "Medium": 1, "Low": 2}
    courses = sorted(db.get_courses(), key=lambda item: (priority_order.get(item["priority"], 3), item["course_id"]))
    list_frame = card(p, f"My Courses ({len(courses)})")
    list_frame.pack(fill="x", padx=5, pady=(8, 10))
    cards_grid = ctk.CTkFrame(list_frame, fg_color="transparent")
    cards_grid.pack(fill="x", padx=10, pady=10)
    for col in range(3):
        cards_grid.grid_columnconfigure(col, weight=1, uniform="course_cards")

    def show_warning(title, message, parent):
        messagebox.showwarning(title, message, parent=parent)

    def open_course_form(course=None, return_to_overview=False):
        is_edit = course is not None
        form_win = ctk.CTkToplevel(app)
        form_win.title("Modify Course" if is_edit else "Add New Course")
        form_win.geometry("780x510")
        form_win.minsize(680, 440)
        form_win.transient(app)

        ctk.CTkLabel(form_win, text="Modify Course" if is_edit else "Add New Course",
                     font=("Segoe UI", 22, "bold")).pack(anchor="w", padx=22, pady=(12, 5))
        body = ctk.CTkScrollableFrame(form_win, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=14, pady=(0, 8))

        ctk.CTkLabel(body, text="Course Information", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=8, pady=(4, 8))
        fields = ctk.CTkFrame(body, fg_color="transparent")
        fields.pack(fill="x", padx=4)
        fields.grid_columnconfigure(1, weight=1)
        fields.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(fields, text="Course Name *").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        name = ctk.CTkEntry(fields, placeholder_text="Enter course name")
        name.grid(row=0, column=1, sticky="ew", padx=6, pady=4)
        ctk.CTkLabel(fields, text="Course Code *").grid(row=0, column=2, sticky="w", padx=6, pady=4)
        code = ctk.CTkEntry(fields, placeholder_text="Enter course code")
        code.grid(row=0, column=3, sticky="ew", padx=6, pady=4)

        ctk.CTkLabel(fields, text="Credits / SKS *").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        credits = ctk.CTkEntry(fields, placeholder_text="e.g. 3")
        credits.grid(row=1, column=1, sticky="ew", padx=6, pady=4)
        ctk.CTkLabel(fields, text="Lecturer *").grid(row=1, column=2, sticky="w", padx=6, pady=4)
        lecturer = ctk.CTkEntry(fields, placeholder_text="Enter lecturer name")
        lecturer.grid(row=1, column=3, sticky="ew", padx=6, pady=4)

        ctk.CTkLabel(fields, text="Priority *").grid(row=2, column=0, sticky="w", padx=6, pady=4)
        priority = ctk.CTkOptionMenu(fields, values=["High", "Medium", "Low"], width=150)
        priority.grid(row=2, column=1, sticky="w", padx=6, pady=4)
        priority.set("Medium")

        ctk.CTkLabel(body, text="Class Schedules *", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=8, pady=(10, 4))
        ctk.CTkLabel(body, text="Every schedule requires a day, start time, end time, and room.",
                     text_color=("#6E6879", "#AAB6C8")).pack(anchor="w", padx=8, pady=(0, 8))
        schedule_box = ctk.CTkFrame(body, fg_color="transparent")
        schedule_box.pack(fill="x", padx=4)
        schedule_rows = []

        def remove_schedule(row_data):
            if len(schedule_rows) <= 1:
                show_warning("Schedule required", "A course must have at least one class schedule.", form_win)
                return
            row_data[0].destroy()
            schedule_rows.remove(row_data)

        def add_schedule(day="Monday", start="", end="", room=""):
            row = ctk.CTkFrame(schedule_box, fg_color=("#ECEAF2", "#242D29"), corner_radius=8)
            row.pack(fill="x", padx=2, pady=4)
            day_menu = ctk.CTkOptionMenu(row, values=weekdays, width=125)
            day_menu.set(day)
            start_entry = ctk.CTkEntry(row, placeholder_text="Start HH:MM", width=112)
            end_entry = ctk.CTkEntry(row, placeholder_text="End HH:MM", width=112)
            room_entry = ctk.CTkEntry(row, placeholder_text="Room *", width=130)
            if start: start_entry.insert(0, start)
            if end: end_entry.insert(0, end)
            if room: room_entry.insert(0, room)
            for widget in (day_menu, start_entry, end_entry, room_entry):
                widget.pack(side="left", padx=4, pady=5)
            row_data = (row, day_menu, start_entry, end_entry, room_entry)
            button(row, "Remove", lambda data=row_data: remove_schedule(data), 72,
                   fg_color=("#C77B8B", "#A94F59"), hover_color=("#B3677A", "#8F3E48")).pack(side="left", padx=4, pady=5)
            schedule_rows.append(row_data)

        if is_edit:
            name.insert(0, course["course_name"] or "")
            code.insert(0, course["course_code"] or "")
            credits.insert(0, str(course["credits"]))
            lecturer.insert(0, course["lecturer"] or "")
            priority.set(course["priority"] or "Medium")
            for schedule in db.get_course_schedules(course["course_id"]):
                add_schedule(schedule["day"], schedule["start_time"], schedule["end_time"], schedule["room"] or "")
        if not schedule_rows:
            add_schedule()

        button(body, "+ Add Another Schedule", add_schedule, 180).pack(anchor="w", padx=8, pady=(6, 10))

        def cancel_form():
            form_win.destroy()
            if is_edit and return_to_overview:
                open_course_detail(course["course_id"])

        def save_course_action():
            nm, cd, cr, lec = name.get().strip(), code.get().strip(), credits.get().strip(), lecturer.get().strip()
            credit_value = positive_credits(cr)
            if not nm or not cd or credit_value is None or not lec:
                show_warning("Validation", "Course name, course code, lecturer, and positive whole-number SKS are required.", form_win)
                return
            try:
                duplicate = db.course_code_exists(cd, course["course_id"] if is_edit else None)
            except (sqlite3.Error, OSError, ValueError) as exc:
                messagebox.showerror("Validation failed", str(exc), parent=form_win)
                return
            if duplicate:
                show_warning("Duplicate code", "Course code already exists.", form_win)
                return

            schedules = []
            time_pattern = re.compile(r"^(?:[01][0-9]|2[0-3]):[0-5][0-9]$")
            for _, day_menu, start_entry, end_entry, room_entry in schedule_rows:
                day, start_time, end_time, room = day_menu.get(), start_entry.get().strip(), end_entry.get().strip(), room_entry.get().strip()
                if not start_time or not end_time or not room:
                    show_warning("Schedule required", "Day, start time, end time, and room are required for every schedule.", form_win)
                    return
                if not time_pattern.fullmatch(start_time) or not time_pattern.fullmatch(end_time) or end_time <= start_time:
                    show_warning("Invalid schedule", "Use valid HH:MM times and make sure end time is later than start time.", form_win)
                    return
                for existing_day, existing_start, existing_end, _ in schedules:
                    if day == existing_day and start_time <= existing_end and end_time >= existing_start:
                        show_warning("Schedule conflict", "Two schedules in this form overlap or touch.", form_win)
                        return
                try:
                    conflicts = db.course_schedule_conflicts(day, start_time, end_time, course["course_id"] if is_edit else None)
                except (sqlite3.Error, OSError, ValueError) as exc:
                    messagebox.showerror("Validation failed", str(exc), parent=form_win)
                    return
                if conflicts:
                    show_warning("Schedule conflict", f'{conflicts[0]["course_name"]} already has a class during this time.', form_win)
                    return
                schedules.append((day, start_time, end_time, room))
            if not schedules:
                show_warning("Schedule required", "Add at least one class schedule.", form_win)
                return
            try:
                if is_edit:
                    db.update_course(course["course_id"], nm, cd, credit_value, lec, priority.get(), schedules, "")
                else:
                    db.save_course(nm, cd, credit_value, lec, priority.get(), schedules, "")
            except Exception as exc:
                messagebox.showerror("Save failed", str(exc), parent=form_win)
                return
            form_win.destroy()
            if is_edit:
                open_course_detail(course["course_id"])
            else:
                refresh()

        footer = ctk.CTkFrame(form_win, fg_color="transparent")
        footer.pack(fill="x", padx=18, pady=(4, 10))
        button(footer, "Save Changes" if is_edit else "Save Course", save_course_action, 140).pack(side="right", padx=(6, 0))
        button(footer, "Cancel", cancel_form, 90, fg_color=("#8F89A6", "#475569"),
               hover_color=("#7B7592", "#59687D")).pack(side="right")
        form_win.grab_set()
        name.focus_set()

    def open_course_detail(course_id):
        course = db.get_course(course_id)
        if not course:
            return
        win = ctk.CTkToplevel(app)
        win.title(f'Course Detail - {course["course_name"]}')
        # Compact window: less vertical scrolling while keeping all course information visible.
        win.geometry("880x610")
        win.minsize(760, 520)
        win.transient(app)

        tabs = ctk.CTkTabview(
            win, corner_radius=12,
            fg_color=("#F5F5F5", "gray17"),
            segmented_button_fg_color=("#DAD7E3", "gray23"),
            segmented_button_selected_color=("#F5C1CE", "#1F6AA5"),
            segmented_button_selected_hover_color=("#EFA9BB", "#144870"),
            segmented_button_unselected_color=("#E3E1EB", "gray42"),
            segmented_button_unselected_hover_color=("#CBC7D6", "gray41"),
            text_color=("#3F3A4A", "#DCE4EE"))
        tabs.pack(fill="both", expand=True, padx=12, pady=12)
        overview = tabs.add("Overview")
        agenda = tabs.add("Course Agenda")
        attend = tabs.add("Course Attendance")

        # Overview is designed as a compact information dashboard, not a long plain-text page.
        overview_body = ctk.CTkScrollableFrame(overview, fg_color="transparent")
        overview_body.pack(fill="both", expand=True, padx=2, pady=2)

        priority_colors = {
            "High": ("#F5C1CE", "#8E3A4F"),
            "Medium": ("#F2DDBF", "#7F5A1E"),
            "Low": ("#D4EBD1", "#3F6B3A"),
        }
        priority_bg, priority_fg = priority_colors.get(course["priority"], priority_colors["Medium"])

        # Header banner gives the course identity and priority a clear visual hierarchy.
        hero = ctk.CTkFrame(overview_body, corner_radius=14, fg_color="#F2C9D1", border_width=1, border_color="#E5B2BD")
        hero.pack(fill="x", padx=8, pady=(7, 12))
        hero_content = ctk.CTkFrame(hero, fg_color="transparent")
        hero_content.pack(fill="x", padx=16, pady=13)
        ctk.CTkLabel(hero_content, text=course["course_name"], font=("Segoe UI", 24, "bold"),
                     text_color="#3F3A4A", anchor="w", wraplength=590).pack(side="left", fill="x", expand=True)
        ctk.CTkLabel(hero_content, text=f'{course["priority"]} Priority', font=("Segoe UI", 12, "bold"),
                     fg_color=priority_bg, text_color=priority_fg, corner_radius=8).pack(side="right", padx=(10, 0), ipadx=10, ipady=6)

        # Four compact information tiles make the overview feel balanced and easy to scan.
        info_grid = ctk.CTkFrame(overview_body, fg_color="transparent")
        info_grid.pack(fill="x", padx=8, pady=(0, 12))
        for col in range(4):
            info_grid.grid_columnconfigure(col, weight=1, uniform="course_info")
        info_items = [
            ("COURSE CODE", course["course_code"]),
            ("CREDITS / SKS", str(course["credits"])),
            ("LECTURER", course["lecturer"] or "-"),
            ("PRIORITY", course["priority"]),
        ]
        for col, (label, value) in enumerate(info_items):
            tile = ctk.CTkFrame(info_grid, corner_radius=11, fg_color="#FFFFFF", border_width=1, border_color="#DDD9E5")
            tile.grid(row=0, column=col, sticky="nsew", padx=4)
            ctk.CTkLabel(tile, text=label, font=("Segoe UI", 12, "bold"), text_color="#6E6879").pack(anchor="w", padx=10, pady=(9, 2))
            ctk.CTkLabel(tile, text=value, font=("Segoe UI", 14, "bold"), text_color="#3F3A4A",
                         anchor="w", wraplength=150).pack(anchor="w", padx=10, pady=(0, 10))

        # Schedule section uses individual compact cards so day, time, and room are visually grouped.
        schedule_heading = ctk.CTkFrame(overview_body, fg_color="transparent")
        schedule_heading.pack(fill="x", padx=10, pady=(0, 5))
        ctk.CTkLabel(schedule_heading, text="Class Schedule", font=("Segoe UI", 17, "bold"),
                     text_color="#3F3A4A").pack(side="left")
        schedules_frame = ctk.CTkFrame(overview_body, fg_color="transparent")
        schedules_frame.pack(fill="x", padx=6, pady=(0, 8))
        schedules = db.get_course_schedules(course_id)
        if schedules:
            for index, schedule in enumerate(schedules):
                schedule_card = ctk.CTkFrame(schedules_frame, corner_radius=10, fg_color="#FFFFFF",
                                             border_width=1, border_color="#DDD9E5")
                schedule_card.pack(fill="x", padx=3, pady=3)
                ctk.CTkLabel(schedule_card, text=schedule["day"], width=120, anchor="w",
                             font=("Segoe UI", 14, "bold"), text_color="#7A3F52").pack(side="left", padx=(12, 5), pady=9)
                ctk.CTkLabel(schedule_card, text=f'{schedule["start_time"]} – {schedule["end_time"]}',
                             anchor="w", font=("Segoe UI", 14, "bold"), text_color="#3F3A4A").pack(side="left", padx=8, pady=9)
                ctk.CTkLabel(schedule_card, text=f'Room  {schedule["room"] or "-"}',
                             anchor="e", font=("Segoe UI", 13), text_color="#6E6879").pack(side="right", padx=12, pady=9)
        else:
            ctk.CTkLabel(schedules_frame, text="No schedule", text_color="#6E6879").pack(anchor="w", padx=12, pady=8)

        actions = ctk.CTkFrame(overview, fg_color="transparent")
        actions.pack(fill="x", padx=12, pady=(3, 9))
        button(actions, "Modify Course", lambda: (win.destroy(), open_course_form(course, True)), 140).pack(side="left", padx=(4, 8))

        def delete_course_action():
            warning = (f'Delete {course["course_name"]} and all its related schedules, attendance records, and tasks?\n\n'
                       "This action cannot be undone.")
            if messagebox.askyesno("Delete Course", warning, parent=win):
                try:
                    db.delete_course(course_id)
                    win.destroy()
                    refresh()
                except Exception as exc:
                    messagebox.showerror("Delete failed", str(exc), parent=win)
        button(actions, "Delete Course", delete_course_action, 130,
               fg_color=("#C77B8B", "#A94F59"), hover_color=("#B3677A", "#8F3E48")).pack(side="left")

        # Course Agenda
        agenda_header = ctk.CTkFrame(agenda, fg_color="transparent")
        agenda_header.pack(fill="x", padx=14, pady=(12, 4))
        ctk.CTkLabel(agenda_header, text="Course Agenda", font=("Segoe UI", 19, "bold")).pack(side="left")
        task_count_label = ctk.CTkLabel(agenda_header, text="0 task remain", font=("Segoe UI", 12, "bold"))
        task_count_label.pack(side="right")
        task_list = ctk.CTkScrollableFrame(agenda)
        task_list.pack(fill="both", expand=True, padx=12, pady=8)

        def open_task_form(task=None):
            is_task_edit = task is not None
            task_win = ctk.CTkToplevel(win)
            task_win.title("Edit Task" if is_task_edit else "Add Task")
            task_win.geometry("500x500")
            task_win.transient(win)
            ctk.CTkLabel(task_win, text="Edit Task" if is_task_edit else "Add New Task", font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=20, pady=(18, 10))
            task_body = ctk.CTkFrame(task_win, fg_color="transparent")
            task_body.pack(fill="both", expand=True, padx=20)
            ctk.CTkLabel(task_body, text="Task Name *").pack(anchor="w", pady=(4, 2))
            task_name = ctk.CTkEntry(task_body, placeholder_text="Enter task name")
            task_name.pack(fill="x", pady=(0, 10))
            ctk.CTkLabel(task_body, text="Deadline Date * (YYYY-MM-DD)").pack(anchor="w", pady=(4, 2))
            task_date = ctk.CTkEntry(task_body, placeholder_text="YYYY-MM-DD")
            task_date.pack(fill="x", pady=(0, 10))
            ctk.CTkLabel(task_body, text="Deadline Time * (HH:MM)").pack(anchor="w", pady=(4, 2))
            task_time = ctk.CTkEntry(task_body, placeholder_text="HH:MM")
            task_time.pack(fill="x", pady=(0, 10))
            ctk.CTkLabel(task_body, text="Description (optional)").pack(anchor="w", pady=(4, 2))
            task_desc = ctk.CTkTextbox(task_body, height=100)
            task_desc.pack(fill="both", expand=True, pady=(0, 10))
            if is_task_edit:
                task_name.insert(0, task["title"] or "")
                task_date.insert(0, task["deadline_date"] or "")
                task_time.insert(0, task["deadline_time"] or "")
                task_desc.insert("1.0", task["description"] or "")

            def save_task_action():
                title = task_name.get().strip()
                due_date = task_date.get().strip()
                due_time = task_time.get().strip()
                description = task_desc.get("1.0", "end").strip()
                if not title or not date_input_ok(due_date) or not time_input_ok(due_time):
                    show_warning("Validation", "Task name, valid deadline date, and valid deadline time are required.", task_win)
                    return
                try:
                    if is_task_edit:
                        db.update_task(task["task_id"], title, course_id, due_date, due_time, description)
                    else:
                        db.save_task(title, course_id, due_date, due_time, description)
                except Exception as exc:
                    messagebox.showerror("Save failed", str(exc), parent=task_win)
                    return
                task_win.destroy()
                render_course_tasks()

            task_footer = ctk.CTkFrame(task_win, fg_color="transparent")
            task_footer.pack(fill="x", padx=20, pady=14)
            button(task_footer, "Save Changes" if is_task_edit else "Save Task", save_task_action, 125).pack(side="right", padx=(6, 0))
            button(task_footer, "Cancel", task_win.destroy, 90, fg_color=("#8F89A6", "#475569"), hover_color=("#7B7592", "#59687D")).pack(side="right")
            task_win.grab_set()
            task_name.focus_set()

        def render_course_tasks():
            for child in task_list.winfo_children():
                child.destroy()
            tasks = db.get_course_tasks(course_id)
            tasks = sorted(tasks, key=lambda t: (0 if t["status"] != "Completed" else 1, t["deadline_date"] or "9999-12-31", t["deadline_time"] or "23:59", t["task_id"]))
            remaining = count_remaining_tasks(tasks)
            task_count_label.configure(text=f"{remaining} task remain")
            if not tasks:
                ctk.CTkLabel(task_list, text="No tasks yet. Add your first task!", text_color=("#6E6879", "#AAB6C8")).pack(anchor="w", padx=12, pady=16)
            for task in tasks:
                completed = task["status"] == "Completed"
                accent = "#A2C99D" if completed else "#C984A0"
                line = ctk.CTkFrame(task_list, corner_radius=12,
                                    fg_color=("#FFFFFF", "#182437"), border_width=1,
                                    border_color=("#DDD9E5", "#334155"))
                line.pack(fill="x", padx=3, pady=5)
                # Bottom accent is decorative; all original task callbacks stay intact.
                ctk.CTkFrame(line, height=3, corner_radius=2, fg_color=accent).pack(
                    side="bottom", fill="x", padx=12, pady=(0, 4))
                main = ctk.CTkFrame(line, fg_color="transparent")
                main.pack(side="left", fill="x", expand=True, padx=10, pady=8)
                ctk.CTkLabel(main, text=task["title"], font=("Segoe UI", 13, "bold"), anchor="w").pack(anchor="w")
                ctk.CTkLabel(main, text=f'Deadline: {fmt_date(task["deadline_date"])}  ·  {task["deadline_time"]}', anchor="w").pack(anchor="w", pady=(2, 0))
                if task["description"]:
                    ctk.CTkLabel(main, text=task["description"], anchor="w", justify="left", wraplength=560, text_color=("#6E6879", "#AAB6C8")).pack(anchor="w", pady=(2, 0))
                controls = ctk.CTkFrame(line, fg_color="transparent")
                controls.pack(side="right", padx=8, pady=8)
                status = "Completed" if task["status"] == "Completed" else "Not Started"
                status_menu = ctk.CTkOptionMenu(
                    controls,
                    values=["Not Started", "Completed"],
                    width=125,
                    fg_color=("#E3E1EB", "#334155") if status == "Not Started" else ("#D4EBD1", "#244B32"),
                    button_color=("#CBC7D6", "#475569") if status == "Not Started" else ("#B9DFB5", "#326B45"),
                    text_color=("#3F3A4A", "#F1F5F9"),
                )

                def update_status_action(value, task_id=task["task_id"], previous=status, menu=status_menu):
                    try:
                        db.update_task_status(task_id, value)
                    except (sqlite3.Error, OSError, ValueError) as exc:
                        # Restore the persisted status if saving fails.
                        menu.set(previous)
                        messagebox.showerror("Update failed", str(exc), parent=win)
                        return
                    render_course_tasks()

                status_menu.configure(command=update_status_action)
                status_menu.set(status)
                status_menu.pack(pady=(0, 5))
                button(controls, "Edit", lambda item=task: open_task_form(item), 65).pack(pady=2)

                def delete_task_action(task_id=task["task_id"], task_title=task["title"]):
                    if messagebox.askyesno("Delete Task", f'Delete "{task_title}"?\n\nThis action cannot be undone.', parent=win):
                        try:
                            db.delete_task(task_id)
                        except (sqlite3.Error, OSError, ValueError) as exc:
                            messagebox.showerror("Delete failed", str(exc), parent=win)
                            return
                        render_course_tasks()
                button(controls, "Delete", delete_task_action, 65, fg_color=("#C77B8B", "#A94F59"), hover_color=("#B3677A", "#8F3E48")).pack(pady=2)

        agenda_footer = ctk.CTkFrame(agenda, fg_color="transparent")
        agenda_footer.pack(fill="x", padx=14, pady=(0, 12))
        button(agenda_footer, "Add Task", lambda: open_task_form(), 110).pack(anchor="w")
        render_course_tasks()

        # Read-only Course Attendance: summary belongs here, not in Course Overview.
        summary = db.get_course_attendance_summary(course_id)
        summary_frame = ctk.CTkFrame(attend, corner_radius=10)
        summary_frame.pack(fill="x", padx=14, pady=(12, 8))
        ctk.CTkLabel(summary_frame, text="Attendance Summary", font=("Segoe UI", 13, "bold")).pack(anchor="w", padx=12, pady=(9, 4))
        counts = ctk.CTkFrame(summary_frame, fg_color="transparent")
        counts.pack(fill="x", padx=8, pady=(0, 8))
        for heading, count in (("Total Present", summary["present"]), ("Total Absent", summary["absent"])):
            tile = ctk.CTkFrame(counts, corner_radius=8)
            tile.pack(side="left", fill="x", expand=True, padx=4)
            ctk.CTkLabel(tile, text=str(count), font=("Segoe UI", 22, "bold")).pack(pady=(8, 0))
            ctk.CTkLabel(tile, text=heading, font=("Segoe UI", 10)).pack(pady=(0, 8))

        # Attendance History remains read-only; confirmation is handled in Attendance Management.
        attendance_top = ctk.CTkFrame(attend, fg_color="transparent")
        attendance_top.pack(fill="x", padx=14, pady=(12, 4))
        ctk.CTkLabel(attendance_top, text="Attendance History", font=("Segoe UI", 18, "bold")).pack(side="left")
        if show_page:
            button(attendance_top, "Go to Attendance Management", lambda: (win.destroy(), show_page("Attendance Management")), 210).pack(side="right")
        ctk.CTkLabel(attend, text="Attendance records are read-only here. Confirm attendance in Attendance Management.",
                     wraplength=760, text_color=("#6E6879", "#AAB6C8")).pack(anchor="w", padx=16, pady=(0, 8))
        history = ctk.CTkScrollableFrame(attend)
        history.pack(fill="both", expand=True, padx=12, pady=8)
        sem_start, sem_end = semester_bounds()
        meetings = [m for m in scheduled_meetings(sem_start, sem_end) if m["course_id"] == course_id]
        if not meetings:
            ctk.CTkLabel(history, text="No class meetings in the selected semester.").pack(anchor="w", padx=12, pady=12)
        for meeting_index, meeting in enumerate(meetings, start=1):
            record = db.get_attendance_record(course_id, meeting["date"])
            raw_status = record["status"] if record else "Unconfirmed"
            if raw_status in ("Present", "Hadir"):
                display_status = "Present"
            elif raw_status in ("Absent", "Absen", "Tidak Hadir"):
                display_status = "Absent"
            else:
                display_status = "Unverified"
            meeting_number = (record["meeting_number"] if record and record.get("meeting_number") else meeting_index)
            line = ctk.CTkFrame(history, corner_radius=8)
            line.pack(fill="x", padx=3, pady=3)
            ctk.CTkLabel(line, text=f'Meeting {meeting_number}', width=115, anchor="w").pack(side="left", padx=10, pady=8)
            ctk.CTkLabel(line, text=f'{fmt_date(meeting["date"])}  ·  {meeting["day"]}  ·  {meeting["start_time"]}–{meeting["end_time"]}', anchor="w").pack(side="left", fill="x", expand=True, padx=8, pady=8)
            ctk.CTkLabel(line, text=display_status, width=150, anchor="e", font=("Segoe UI", 11, "bold")).pack(side="right", padx=10, pady=8)

    # Course Card list: same order, three columns, one card per course.
    for index, course in enumerate(courses):
        row_index, col_index = divmod(index, 3)
        schedules = db.get_course_schedules(course["course_id"])
        box = _charcoal_course_card(cards_grid, course, schedules,
                                    lambda cid=course["course_id"]: open_course_detail(cid))
        box.grid(row=row_index, column=col_index, sticky="nsew", padx=7, pady=7)

    if not courses:
        ctk.CTkLabel(cards_grid, text="No courses yet. Add your first course!",
                     text_color=("#6E6879", "#AAB6C8"), font=("Segoe UI", 13)).grid(row=0, column=0, columnspan=3, sticky="ew", padx=12, pady=28)
    add_bar = ctk.CTkFrame(p, fg_color="transparent")
    add_bar.pack(fill="x", padx=8, pady=(0, 18))
    ctk.CTkButton(add_bar, text="+ Add Course", command=lambda: open_course_form(),
                  width=145, height=38, corner_radius=10, fg_color="#F5C1CE",
                  hover_color="#EFA9BB", text_color="#7A3F52",
                  font=("Segoe UI", 12, "bold")).pack(side="right", padx=4)
