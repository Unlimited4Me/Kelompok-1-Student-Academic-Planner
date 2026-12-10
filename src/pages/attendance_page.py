"""Attendance Management, Weekly Attendance and Attendance Log — Member 3."""
import math
import sqlite3
import tkinter as tk
from tkinter import font as tkfont, messagebox
from datetime import date, datetime, time, timedelta
import customtkinter as ctk
from PIL import Image, ImageDraw, ImageOps, ImageFilter, ImageTk
from app_context import widen_scrollbar

# Pastel text colours (light, dark) for Hadir / Tidak Hadir.
_HADIR_COLOR = ("#3F6B3A", "#86D08E")
_ABSEN_COLOR = ("#8E3A4F", "#F0A0B4")


def semester_bounds(dependencies):
    """
    Mengambil tanggal awal dan akhir semester
    dari pengaturan database.
    """

    db = dependencies["db"]

    try:
        s = date.fromisoformat(
            db.get_setting("semester_start", "2026-09-01")
        )
    except ValueError:
        s = date(2026, 9, 1)

    try:
        e = date.fromisoformat(
            db.get_setting("semester_end", "2027-01-31")
        )
    except ValueError:
        e = date(2027, 1, 31)

    return s, e


def scheduled_meetings(start_date, end_date, dependencies):
    """
    Membentuk daftar pertemuan berdasarkan
    jadwal setiap mata kuliah.
    """

    db = dependencies["db"]
    weekdays = dependencies["WEEKDAYS"]

    out = []
    courses = db.get_courses()

    for course in courses:
        schedules = db.get_course_schedules(course["course_id"])

        for sch in schedules:

            # Abaikan data jadwal dengan nama hari yang tidak valid.
            # Ini mencegah ValueError tanpa mengubah jadwal yang valid.
            schedule_day = sch["day"]
            if not isinstance(schedule_day, str) or schedule_day not in weekdays:
                continue

            target = weekdays.index(schedule_day)

            d = start_date + timedelta(
                days=(target - start_date.weekday()) % 7
            )

            while d <= end_date:

                out.append({
                    "course_id": course["course_id"],
                    "course_name": course["course_name"],
                    "date": d.isoformat(),
                    "day": sch["day"],
                    "start_time": sch["start_time"],
                    "end_time": sch["end_time"],
                    "room": sch["room"]
                })

                d += timedelta(days=7)

    return sorted(
        out,
        key=lambda x: (x["date"], x["start_time"])
    )


def _molten_attendance_surface(width, height, active=False, variant=0):
    """Soft pastel liquid ribbons, rendered locally; no external assets.
    variant 0 = rose (F2C9D1 family), variant 1 = lavender (CBC7D6 family)."""
    w,h = width,height
    if variant == 0:
        a, b = (250,232,236), (242,201,209)
        ribbon_set = [((245,193,206,170),.00,.14),((255,255,255,150),.07,.075),((242,221,191,160),.115,.025),((233,168,181,110),.18,.065)]
    else:
        a, b = (234,232,240), (203,199,214)
        ribbon_set = [((181,175,197,170),.00,.14),((255,255,255,150),.07,.075),((208,242,242,160),.115,.025),((169,163,191,110),.18,.065)]
    image = Image.new("RGBA", (w,h), b+(255,))
    d = ImageDraw.Draw(image)
    for y in range(h):
        t=y/max(1,h-1)
        d.line((0,y,w,y),fill=tuple(round(a[i]*(1-t)+b[i]*t) for i in range(3))+(255,))
    ribbons=Image.new("RGBA",(w,h)); rd=ImageDraw.Draw(ribbons)
    # Keep the middle calm for dark text; the flowing accents stay at the edges.
    for k,(color,shift,thick) in enumerate(ribbon_set):
        points=[]
        for x in range(0,w+max(1,w//100),max(1,w//100)):
            t=x/max(1,w); y=h*(.98+shift-.22*math.sin(t*math.pi*1.65+.55)-.14*math.sin(t*math.pi*2.8+variant*.7))
            points.append((x,y))
        rd.line(points,fill=color,width=max(1,int(h*thick)),joint="curve")
    ribbons=ribbons.filter(ImageFilter.GaussianBlur(max(.6,h*.009)))
    image=Image.alpha_composite(image,ribbons)
    if active:
        image=Image.alpha_composite(image,Image.new("RGBA",(w,h),(255,255,255,45)))
    return image


def _attendance_folder_navigation(parent, show_page):
    """Centered, closely spaced pastel staircase folder navigation."""
    bg = "#F5F5F5"
    stage = ctk.CTkFrame(parent, fg_color=bg, corner_radius=0, height=252)
    stage.pack(fill="both", expand=True, padx=3, pady=3)
    stage.pack_propagate(False)
    themes = [
        # (target, description, accent = text/icon colour, mid = pastel base, pale = idle outline)
        ("Weekly Attendance", "Review & confirm classes", "#7A3F52", "#F2C9D1", "#E5B2BD"),
        ("Attendance Log", "Semester attendance history", "#4F4A6A", "#CBC7D6", "#B5AFC5"),
    ]
    buttons = []
    def shape(points, scale):
        # Rounded path via sampled quadratic curves; all coordinates normalized.
        out = []
        for item in points:
            if len(item) == 2:
                out.append((item[0]*scale[0], item[1]*scale[1]))
            else:
                x0,y0 = out[-1]; x0/=scale[0]; y0/=scale[1]
                cx,cy,x,y = item
                for i in range(1,13):
                    t=i/12; u=1-t
                    out.append(((u*u*x0+2*u*t*cx+t*t*x)*scale[0],
                                (u*u*y0+2*u*t*cy+t*t*y)*scale[1]))
        return out
    back=[(.055,.21),(.055,.10,.12,.10),(.42,.10),(.47,.10,.51,.055),(.55,.015,.61,.015),(.89,.015),(.95,.015,.95,.12),(.95,.79),(.055,.79)]
    front=[(.025,.38),(.025,.25,.10,.25),(.34,.25),(.40,.25,.45,.34),(.49,.40,.55,.40),(.90,.40),(.975,.40,.975,.52),(.975,.83),(.975,.95,.90,.95),(.10,.95),(.025,.95,.025,.83)]
    def artwork(w,h,accent,mid,pale,active):
        S=3; W,H=w*S,h*S
        canvas=Image.new("RGBA",(W,H),(0,0,0,0))
        fm=Image.new("L",(W,H),0); bm=fm.copy()
        ImageDraw.Draw(fm).polygon(shape(front,(W,H*.97)),fill=255)
        ImageDraw.Draw(bm).polygon(shape(back,(W,H*.97)),fill=255)
        shadow=Image.new("L",(W,H),0)
        shadow.paste(fm,(0,int(H*.045)))
        shadow=shadow.filter(ImageFilter.GaussianBlur(3*S)).point(lambda v:int(v*.23))
        layer=Image.new("RGBA",(W,H),"#8F8A9E"); layer.putalpha(shadow); canvas.alpha_composite(layer)
        # Two independently clipped layers retain the recognizable folder tab.
        variant=0 if mid=="#F2C9D1" else 1
        back_layer=ImageOps.flip(_molten_attendance_surface(W,H,active,variant))
        back_layer=Image.alpha_composite(back_layer,Image.new("RGBA",(W,H),(176,168,196,70)))
        back_layer.putalpha(bm); canvas.alpha_composite(back_layer)
        front_layer=_molten_attendance_surface(W,H,active,variant)
        front_layer.putalpha(fm); canvas.alpha_composite(front_layer)
        path=shape(front,(W,H*.97))
        ImageDraw.Draw(canvas).line(path+[path[0]],fill=accent if active else pale,width=max(1,int(1.2*S)),joint="curve")
        return ImageTk.PhotoImage(canvas.resize((w,h),Image.Resampling.LANCZOS))
    for target,desc,accent,mid,pale in themes:
        cv=tk.Canvas(stage,highlightthickness=0,bd=0,bg=bg,cursor="hand2",takefocus=1)
        state={"active":False,"focus":False,"size":(0,0)}
        def render(cv=cv,state=state,target=target,desc=desc,accent=accent,mid=mid,pale=pale):
            w,h=state["size"]
            if w<100 or h<80:return
            cv.delete("all")
            active=state["active"] or state["focus"]
            # Leave top/bottom space for the lift animation and shadow.
            key=(w,h,active)
            if state.get("image_key")!=key:
                state["image"]=artwork(w-4,h-9,accent,mid,pale,active)
                state["image_key"]=key
            im=state["image"]; cv._folder_photo=im
            dy=1 if active else 5
            cv.create_image(2,dy,image=im,anchor="nw")
            x=15; yy=dy+int(h*.35)
            if target=="Weekly Attendance":
                cv.create_rectangle(x,yy-5,x+20,yy+13,outline=accent,width=2)
                cv.create_line(x,yy+1,x+20,yy+1,fill=accent,width=2)
                cv.create_line(x+5,yy-8,x+5,yy-1,fill=accent,width=2)
                cv.create_line(x+15,yy-8,x+15,yy-1,fill=accent,width=2)
                cv.create_line(x+5,yy+7,x+9,yy+10,x+15,yy+4,fill=accent,width=2)
            else:
                cv.create_rectangle(x+2,yy-7,x+18,yy+14,outline=accent,width=2)
                for o in (0,5,10):cv.create_line(x+6,yy+o-3,x+14,yy+o-3,fill=accent,width=1.5)
            font=tkfont.Font(family="Segoe UI",size=-max(12,min(19,w//14)),weight="bold")
            subfont=tkfont.Font(family="Segoe UI",size=-max(10,min(13,w//21)))
            cv._folder_fonts=(font,subfont)
            title=target; description=desc
            cv.create_text(x,dy+int(h*.51),text=title,anchor="nw",font=font,fill=accent,width=w-30)
            # Keep the arrow separate from descriptive text.
            cv.create_text(x,dy+int(h*.67),text=description,anchor="nw",font=subfont,fill="#5E5868",width=w-55)
            ax=w-24; ay=dy+int(h*.76)
            cv.create_oval(ax-13,ay-13,ax+13,ay+13,fill=accent,outline="#FFFFFF")
            cv.create_line(ax-6,ay,ax+6,ay,ax+1,ay-5,fill="white",width=2,capstyle="round",joinstyle="round")
            cv.create_line(ax+6,ay,ax+1,ay+5,fill="white",width=2,capstyle="round")
        def change(key,value,state=state,render=render):
            if state[key]!=value:state[key]=value; render()
        cv.bind("<Enter>",lambda e,change=change:change("active",True))
        cv.bind("<Leave>",lambda e,change=change:change("active",False))
        cv.bind("<FocusIn>",lambda e,change=change:change("focus",True))
        cv.bind("<FocusOut>",lambda e,change=change:change("focus",False))
        cv.bind("<Button-1>",lambda e,target=target:show_page(target))
        cv.bind("<Return>",lambda e,target=target:show_page(target))
        cv.bind("<space>",lambda e,target=target:show_page(target))
        buttons.append((cv,state,render))
    def layout(event=None):
        width=stage.winfo_width(); height=stage.winfo_height()
        if width<100 or height<80:return
        # Center the pair as a group rather than anchoring at opposite corners.
        gap=12
        w=min(330,max(120,(width-18-gap)//2)); h=max(120,min(190,int(w*.62)))
        if width<315:
            w=max(120,min(280,width-20)); h=max(120,int(w*.62))
            needed=2*h+12
            if height<needed: stage.configure(height=stage._reverse_widget_scaling(needed))
            x=max(0,(width-w)//2)
            coords=[(x,h+8),(x,2)]
        else:
            offset=min(48,max(0,height-h-10))
            left=max(0,(width-(2*w+gap))//2)
            top=max(2,(height-h-offset)//2)
            coords=[(left,top+offset),(left+w+gap,top)]
        for (cv,state,render),(x,y) in zip(buttons,coords):
            cv.place(x=x,y=y,width=w,height=h)
            if state["size"]!=(w,h):state["size"]=(w,h);render()
    stage.bind("<Configure>",layout)
    stage.after_idle(layout)
    return stage


def page_attendance(dependencies):
    """Attendance overview following the MVP wireframe layout."""
    db = dependencies["db"]
    ctk = dependencies["ctk"]
    scroll_page = dependencies["scroll_page"]
    page_header = dependencies["page_header"]
    fmt_date = dependencies["fmt_date"]
    show_page = dependencies["show_page"]

    p = scroll_page()
    p.configure(fg_color="#F5F5F5")
    widen_scrollbar(p)
    page_header(
        p,
        "Attendance Management",
        "Monitor and manage your class attendance"
    )

    start, end = semester_bounds(dependencies)
    meetings = scheduled_meetings(start, end, dependencies)
    scheduled_keys = {(m["course_id"], m["date"]) for m in meetings}
    records = [
        r for r in db.get_attendance()
        if start.isoformat() <= r["meeting_date"] <= end.isoformat()
        and (r["course_id"], r["meeting_date"]) in scheduled_keys
    ]
    pending = [
        item for item in db.get_pending_attendance()
        if start.isoformat() <= item["date"] <= end.isoformat()
        and item["day"] in _WA_DAYS
        and (item["course_id"], item["date"]) in scheduled_keys
    ]

    # Count every scheduled meeting exactly once. The Pending Confirmation
    # list is intentionally due-only, so it must NOT be used for the semester
    # summary: future meetings are also not yet confirmed.
    counts = db.get_attendance_status_counts(meetings, records)
    present = counts["present"]
    absent = counts["absent"]
    total_meetings = counts["total"]
    # Includes upcoming meetings; the Pending Confirmation list below remains
    # restricted to past meetings whose class end time has already passed.
    unconfirmed = counts["unconfirmed"]

    # Overview: 2x2 summary cards on the left, navigation cards on the right.
    overview = ctk.CTkFrame(p, fg_color="transparent")
    overview.pack(fill="x", padx=8, pady=(8, 14))
    overview.grid_columnconfigure(0, weight=1, uniform="overview")
    overview.grid_columnconfigure(1, weight=1, uniform="overview")

    left = ctk.CTkFrame(
        overview, corner_radius=16, border_width=1,
        border_color="#DDD9E5", fg_color="#FFFFFF"
    )
    left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
    ctk.CTkLabel(left, text="Overview", font=("Segoe UI", 19, "bold"), text_color="#7A3F52").pack(
        anchor="w", padx=18, pady=(15, 2)
    )
    ctk.CTkLabel(
        left, text="Attendance summary for the current semester",
        font=("Segoe UI", 11), text_color=("#6E6879", "#AAB6C8")
    ).pack(anchor="w", padx=18, pady=(0, 12))

    stats = ctk.CTkFrame(left, fg_color="transparent")
    stats.pack(fill="both", expand=True, padx=10, pady=(0, 12))
    for col in range(2):
        stats.grid_columnconfigure(col, weight=1, uniform="stat")
    stat_items = [
        ("Total Present", present, "#3F6B3A", "#D4EBD1"),
        ("Total Absent", absent, "#8E3A4F", "#F5C1CE"),
        ("Unverified", unconfirmed, "#7F5A1E", "#F2DDBF"),
        ("Total Meetings", total_meetings, "#4F4A6A", "#CBC7D6"),
    ]
    for index, (label, value, accent, surface) in enumerate(stat_items):
        stat = ctk.CTkFrame(
            stats, corner_radius=12, border_width=1,
            border_color=surface, fg_color=surface
        )
        stat.grid(row=index // 2, column=index % 2, sticky="nsew", padx=6, pady=6)
        ctk.CTkLabel(
            stat, text=label, font=("Segoe UI", 12, "bold"),
            text_color=accent
        ).pack(anchor="w", padx=14, pady=(12, 3))
        ctk.CTkLabel(
            stat, text=str(value), font=("Segoe UI", 25, "bold"),
            text_color=accent
        ).pack(anchor="w", padx=14, pady=(0, 12))

    right = ctk.CTkFrame(overview, fg_color="#F5F5F5", corner_radius=0)
    right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
    _attendance_folder_navigation(right, show_page)

    # Pending Confirmation section, arranged like the wireframe's three-part rows.
    separator = ctk.CTkFrame(p, height=2, fg_color="#CBC7D6")
    separator.pack(fill="x", padx=8, pady=(0, 14))
    pending_box = ctk.CTkFrame(
        p, corner_radius=16, border_width=1,
        border_color="#DDD9E5", fg_color="#FFFFFF"
    )
    pending_box.pack(fill="x", padx=8, pady=(0, 12))
    ctk.CTkLabel(
        pending_box, text="Pending Confirmation",
        font=("Segoe UI", 19, "bold"), text_color="#7A3F52"
    ).pack(anchor="w", padx=16, pady=(14, 2))
    ctk.CTkLabel(
        pending_box, text="Review class meetings awaiting attendance confirmation.",
        font=("Segoe UI", 11), text_color=("#6E6879", "#AAB6C8")
    ).pack(anchor="w", padx=16, pady=(0, 10))

    if not pending:
        ctk.CTkLabel(
            pending_box,
            text="No past class meetings are waiting for confirmation.",
            font=("Segoe UI", 11), text_color=("#6E6879", "#AAB6C8")
        ).pack(anchor="w", padx=18, pady=18)
    else:
        for item in pending:
            row = ctk.CTkFrame(pending_box, corner_radius=9, fg_color="#F2ECD3")
            row.pack(fill="x", padx=12, pady=4)
            row.grid_columnconfigure(0, weight=3, uniform="pending")
            row.grid_columnconfigure(1, weight=3, uniform="pending")
            row.grid_columnconfigure(2, weight=0)
            course_label = ctk.CTkLabel(
                row, text=item["course_name"], anchor="w", justify="left",
                font=("Segoe UI", 13, "bold"), text_color="#3F3A4A", height=1, wraplength=250)
            course_label.grid(row=0, column=0, sticky="ew", padx=(12, 8), pady=10)
            schedule_label = ctk.CTkLabel(
                row, text=f'{item["day"]}, {fmt_date(item["date"])} • {item["start_time"]}–{item["end_time"]}',
                anchor="w", justify="left", font=("Segoe UI", 12), text_color="#6E6879", height=1, wraplength=250)
            schedule_label.grid(row=0, column=1, sticky="ew", padx=8, pady=10)
            def fit_pending(event, course=course_label, schedule=schedule_label):
                available = max(140, (event.width-155)//2-24)
                course.configure(wraplength=available)
                schedule.configure(wraplength=available)
            row.bind("<Configure>", fit_pending, add="+")
            def open_pending(day=item["date"]):
                dependencies["weekly_target_date"] = date.fromisoformat(day)
                show_page("Weekly Attendance")
            ctk.CTkButton(row, text="Confirm", width=104, height=32,
                          fg_color="#F2DDBF", hover_color="#E8CBA2", text_color="#7F5A1E",
                          font=("Segoe UI", 12, "bold"), corner_radius=8,
                          command=open_pending).grid(row=0, column=2, padx=12, pady=8, sticky="e")


def _attendance_navigation_style(ctk):
    """Shared light/dark navigation style for attendance subpages."""
    dark = ctk.get_appearance_mode().lower() == 'dark'
    bg, panel, line = ('#0B1220', '#182437', '#334155') if dark else ('#F5F5F5', '#FFFFFF', '#DDD9E5')
    fg, muted = ('#F1F5F9', '#B7C5D8') if dark else ('#3F3A4A', '#6E6879')
    header = '#26364D' if dark else '#E3E1EB'
    inactive = '#121C2B' if dark else '#ECEAF0'
    today_bg = '#1D3B63' if dark else '#D0F2F2'
    def label(parent, text='', size=10, bold=False, color=None, background=None, **kw):
        return tk.Label(parent, text=text, font=('Segoe UI', size, 'bold' if bold else 'normal'),
                        fg=color or fg, bg=background or bg, **kw)
    prim_bg, prim_hover, prim_fg = ('#2563EB', '#1D4ED8', 'white') if dark else ('#F5C1CE', '#EFA9BB', '#3F3A4A')
    def btn(parent, text, command, primary=False, **kw):
        return tk.Button(parent, text=text, command=command, font=('Segoe UI', 10, 'bold'),
                         bg=prim_bg if primary else header, fg=prim_fg if primary else fg,
                         activebackground=prim_hover if primary else today_bg,
                         activeforeground=prim_fg if primary else fg, disabledforeground=muted,
                         relief='flat', bd=0, padx=10, pady=6, cursor='hand2',
                         highlightthickness=1, highlightbackground=line, **kw)
    return dark, bg, panel, line, fg, muted, header, inactive, today_bg, label, btn


def _attendance_back_button(parent, background, command):
    """Shared liquid-red back control for both attendance subpages."""
    font=tkfont.Font(family="Segoe UI",size=11,weight="bold")
    text="Back to Attendance Management"
    w=max(300,font.measure(text)+62); h=max(44,font.metrics("linespace")+22)
    cv=tk.Canvas(parent,width=w,height=h,bg=background,highlightthickness=0,bd=0,cursor="hand2",takefocus=1)
    state={"hover":False,"focus":False}
    images={}
    def render():
        active=state["hover"] or state["focus"]
        if active not in images:
            S=3; W,H=w*S,h*S
            img=Image.new("RGBA",(W,H)); mask=Image.new("L",(W,H))
            bounds=(2*S,2*S,W-3*S,H-4*S)
            ImageDraw.Draw(mask).rounded_rectangle(bounds,radius=12*S,fill=255)
            shadow=Image.new("L",(W,H)); shadow.paste(mask,(0,2*S))
            shadow=shadow.filter(ImageFilter.GaussianBlur(1.4*S)).point(lambda v:int(v*.22))
            layer=Image.new("RGBA",(W,H),"#8F8A9E"); layer.putalpha(shadow); img.alpha_composite(layer)
            layer=_molten_attendance_surface(W,H,active,0); layer.putalpha(mask); img.alpha_composite(layer)
            ImageDraw.Draw(img).rounded_rectangle(bounds,radius=12*S,outline="#C98494" if active else "#DDB0BA",width=S)
            images[active]=ImageTk.PhotoImage(img.resize((w,h),Image.Resampling.LANCZOS))
        cv.delete("all"); cv.create_image(0,0,anchor="nw",image=images[active]); cv._back_photo=images[active]
        y=h//2-1
        cv.create_line(17,y,31,y,fill="#7A3F52",width=2,capstyle="round")
        cv.create_line(17,y,23,y-6,fill="#7A3F52",width=2,capstyle="round")
        cv.create_line(17,y,23,y+6,fill="#7A3F52",width=2,capstyle="round")
        cv.create_text(42,y,anchor="w",text=text,fill="#7A3F52",font=font)
    def change(k,v):
        state[k]=v; render()
    for event,k,v in [("<Enter>","hover",True),("<Leave>","hover",False),("<FocusIn>","focus",True),("<FocusOut>","focus",False)]:
        cv.bind(event,lambda e,k=k,v=v:change(k,v))
    for event in ("<Button-1>","<Return>","<space>"):
        cv.bind(event,lambda e:command())
    render()
    return cv


def _attendance_subpage_header(parent, heading, subtitle, show_page, style):
    _, bg, _, _, _, muted, _, _, _, label, _ = style
    label(parent, heading, 22, True, anchor='w').pack(fill='x')
    row = tk.Frame(parent, bg=bg)
    row.pack(fill='x', pady=(3, 9))
    back_btn = _attendance_back_button(row,bg,lambda: show_page('Attendance Management'))
    back_btn.pack(side='right')
    label(row, subtitle, 10, color=muted, anchor='w', justify='left').pack(side='left', fill='x', expand=True, padx=(0, 8))


def _attendance_viewport(parent, background, horizontal=False, always_scroll=False):
    """Scrollable content area, not a scrolling page. Hide unused scrollbars."""
    host = tk.Frame(parent, bg=background)
    host.pack(fill="both", expand=True, padx=6, pady=(0, 6))
    host.grid_rowconfigure(0, weight=1)
    host.grid_columnconfigure(0, weight=1)
    canvas = tk.Canvas(host, bg=background, highlightthickness=0, width=1, height=1)
    canvas.grid(row=0, column=0, sticky="nsew")
    vbar = tk.Scrollbar(host, orient="vertical", command=canvas.yview)
    hbar = tk.Scrollbar(host, orient="horizontal", command=canvas.xview)
    canvas.configure(yscrollcommand=vbar.set, xscrollcommand=hbar.set)
    inner = tk.Frame(canvas, bg=background)
    window = canvas.create_window(0, 0, anchor="nw", window=inner)
    pending = {"id": None}

    def sync():
        pending["id"] = None
        if not canvas.winfo_exists():
            return
        width = canvas.winfo_width()
        height = canvas.winfo_height()
        required_w = inner.winfo_reqwidth()
        required_h = inner.winfo_reqheight()
        canvas.itemconfigure(window, width=max(width, required_w) if horizontal else width,
                             height=max(height, required_h))
        canvas.configure(scrollregion=(0, 0, max(width, required_w) if horizontal else width,
                                       max(height, required_h)))
        # Account for space already occupied by a scrollbar to avoid oscillation.
        available_h = height + (hbar.winfo_height() if hbar.winfo_ismapped() else 0)
        available_w = width + (vbar.winfo_width() if vbar.winfo_ismapped() else 0)
        need_h = horizontal and (always_scroll or required_w > available_w)
        need_v = always_scroll or required_h > available_h - (hbar.winfo_reqheight() if need_h else 0)
        if horizontal and required_w > available_w - (vbar.winfo_reqwidth() if need_v else 0):
            need_h = True
        need_v = need_v or required_h > available_h - (hbar.winfo_reqheight() if need_h else 0)
        if need_v:
            vbar.grid(row=0, column=1, sticky="ns")
        else:
            vbar.grid_remove(); canvas.yview_moveto(0)
        if need_h:
            hbar.grid(row=1, column=0, sticky="ew")
        else:
            hbar.grid_remove(); canvas.xview_moveto(0)

    def request_sync(event=None):
        if pending["id"] is None:
            pending["id"] = canvas.after_idle(sync)

    def cancel(event):
        if event.widget is canvas and pending["id"] is not None:
            canvas.after_cancel(pending["id"])
            pending["id"] = None

    inner.bind("<Configure>", request_sync)
    canvas.bind("<Configure>", request_sync)
    canvas.bind("<Destroy>", cancel)
    inner._refresh_viewport = request_sync
    request_sync()
    return inner


def _history_status_summary(statuses):
    """Group repeated session labels without discarding their multiplicity."""
    if not statuses:
        return "No class"
    counts = {}
    for status in statuses:
        counts[status] = counts.get(status, 0) + 1
    return "\n".join(f"{status} ×{count}" if count > 1 else status
                     for status, count in counts.items())


def page_attendance_log(dependencies):
    """Read-only attendance history, displayed as Course x Week matrix."""
    db = dependencies["db"]
    ctk = dependencies["ctk"]
    scroll_page = dependencies["scroll_page"]
    card = dependencies["card"]
    show_page = dependencies["show_page"]
    datetime_class = dependencies["datetime"]

    p = scroll_page(fixed=True)
    style = _attendance_navigation_style(ctk)
    heading = tk.Frame(p, bg=style[1])
    heading.pack(fill='x', padx=4, pady=4)
    _attendance_subpage_header(heading, 'Attendance Log',
        'Semester attendance history by course and academic week', show_page, style)

    start, end = semester_bounds(dependencies)
    meetings = scheduled_meetings(start, end, dependencies)
    courses = db.get_courses()
    all_records = db.get_attendance()
    weeks = max(1, ((end - start).days // 7) + 1)

    # Horizontal course summary cards, each with present/absent totals.
    summary_title = ctk.CTkLabel(
        p, text="Courses", font=("Segoe UI", 17, "bold")
    )
    summary_title.pack(anchor="w", padx=10, pady=(8, 3))
    summary_scroll = ctk.CTkScrollableFrame(
        p, orientation="horizontal", height=112,
        fg_color="transparent"
    )
    widen_scrollbar(summary_scroll, True)
    summary_scroll.pack(fill="x", padx=5, pady=(0, 5))

    for course in courses:
        course_meetings = [m for m in meetings if m["course_id"] == course["course_id"]]
        valid_dates = {m["date"] for m in course_meetings}
        course_records = [
            r for r in all_records
            if r["course_id"] == course["course_id"]
            and r["meeting_date"] in valid_dates
        ]
        present = sum(1 for r in course_records if r["status"] in ("Present", "Hadir"))
        absent = sum(1 for r in course_records if r["status"] in ("Absent", "Tidak Hadir"))
        b = ctk.CTkFrame(
            summary_scroll, width=235, height=104, corner_radius=14,
            border_width=1, border_color=("#DDD9E5", "#334155"),
            fg_color=("#F8F1F7", "#182437")
        )
        b.pack(side="left", padx=6, pady=5)
        b.pack_propagate(False)
        ctk.CTkFrame(b, height=4, corner_radius=2, fg_color="#D4C8ED").pack(side="bottom", fill="x", padx=10, pady=(0, 4))
        ctk.CTkLabel(
            b, text=course["course_name"], font=("Segoe UI", 14, "bold"),
            wraplength=205, justify="left"
        ).pack(anchor="w", padx=13, pady=(6, 2))
        ctk.CTkLabel(
            b, text=f"Present   {present}", font=("Segoe UI", 13, "bold"), height=18,
            text_color=_HADIR_COLOR
        ).pack(anchor="w", padx=13, pady=1)
        ctk.CTkLabel(
            b, text=f"Absent   {absent}", font=("Segoe UI", 13, "bold"), height=18,
            text_color=_ABSEN_COLOR
        ).pack(anchor="w", padx=13, pady=(1, 3))

    # Matrix table with both vertical and horizontal scrolling.
    table = card(p, "Attendance History")
    table.pack(fill="both", expand=True, padx=5, pady=4)
    ctk.CTkLabel(
        table,
        text="Read-only history. Repeated session statuses are grouped by count.",
        font=("Segoe UI", 13), text_color=("#6E6879", "#AAB6C8")
    ).pack(anchor="w", padx=14, pady=(0, 7))

    matrix = _attendance_viewport(table, style[2], horizontal=True, always_scroll=True)
    matrix.grid_columnconfigure(0, minsize=320, weight=0)
    for w in range(weeks):
        matrix.grid_columnconfigure(w + 1, minsize=164, weight=0)

    header_bg = ("#E3E1EB", "#26364D")
    header = ctk.CTkFrame(matrix, fg_color=header_bg, corner_radius=8)
    header.grid(row=0, column=0, columnspan=weeks + 1, sticky="ew", pady=(0, 4))
    ctk.CTkLabel(
        header, text="Courses", width=310, anchor="w",
        font=("Segoe UI", 14, "bold"), height=24
    ).grid(row=0, column=0, sticky="w", padx=10, pady=4)
    for w in range(weeks):
        ctk.CTkLabel(
            header, text=f"Week {w + 1}", width=156, height=24,
            font=("Segoe UI", 13, "bold"), justify="center"
        ).grid(row=0, column=w + 1, padx=2, pady=4)

    for course_index, course in enumerate(courses, start=1):
        row_bg = ("#FFFFFF", "#182437") if course_index % 2 else ("#F1F0F5", "#202E43")
        row_frame = ctk.CTkFrame(matrix, fg_color=row_bg, corner_radius=7)
        row_frame.grid(row=course_index, column=0, columnspan=weeks + 1, sticky="ew", pady=1)
        ctk.CTkLabel(
            row_frame, text=course["course_name"], width=310,
            anchor="w", font=("Segoe UI", 13), wraplength=300, justify="left", height=24
        ).grid(row=0, column=0, sticky="w", padx=10, pady=3)

        course_meetings = [m for m in meetings if m["course_id"] == course["course_id"]]
        course_records = {
            r["meeting_date"]: r["status"] for r in all_records
            if r["course_id"] == course["course_id"]
        }
        for w in range(weeks):
            week_start = start + timedelta(days=w * 7)
            week_end = min(week_start + timedelta(days=6), end)
            weekly = [
                m for m in course_meetings
                if week_start.isoformat() <= m["date"] <= week_end.isoformat()
            ]
            status_labels = []
            status_color = ("#6E6879", "#AAB6C8")
            for meeting in weekly:
                status = course_records.get(meeting["date"])
                if status in ("Present", "Hadir"):
                    status_labels.append("Present")
                elif status in ("Absent", "Tidak Hadir"):
                    status_labels.append("Absent")
                else:
                    try:
                        meeting_end = datetime_class.strptime(
                            meeting["date"] + " " + meeting["end_time"], "%Y-%m-%d %H:%M"
                        )
                        status_labels.append(
                            "Unverified" if meeting_end <= datetime_class.now() else "Upcoming"
                        )
                    except (ValueError, TypeError):
                        status_labels.append("Unverified")
            display = _history_status_summary(status_labels)
            if "Absent" in status_labels:
                status_color = _ABSEN_COLOR
            elif status_labels and all(x == "Present" for x in status_labels):
                status_color = _HADIR_COLOR
            ctk.CTkLabel(
                row_frame, text=display, width=156, wraplength=148,
                font=("Segoe UI", 13), text_color=status_color, height=24,
                justify="center"
            ).grid(row=0, column=w + 1, padx=2, pady=3)
    matrix._refresh_viewport()

# Weekly Attendance helpers: kept independent of Tk for regression tests.
_WA_DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
_WA_FINAL = {"Present": "Present", "Hadir": "Present", "Absent": "Absent", "Tidak Hadir": "Absent"}
_WA_PENDING = {None, "Unconfirmed", "Unverified", "Belum dikonfirmasi"}


def _wa_minutes(value):
    try:
        h, m = map(int, value.split(":"))
        return h * 60 + m if 0 <= h < 24 and 0 <= m < 60 else None
    except (AttributeError, ValueError, TypeError):
        return None


def _wa_monday(day):
    return day - timedelta(days=day.weekday())


def _wa_week(day, start, end):
    return min(max(_wa_monday(day), _wa_monday(start)), _wa_monday(end))


def _wa_meetings(ws, start, end, dependencies):
    first, last = max(ws, start), min(ws + timedelta(days=4), end)
    if first > last:
        return [], []
    valid, invalid = [], []
    for m in scheduled_meetings(first, last, dependencies):
        if m['day'] not in _WA_DAYS:
            continue
        a, b = _wa_minutes(m['start_time']), _wa_minutes(m['end_time'])
        if a is None or b is None or b <= a:
            invalid.append(m)
        else:
            valid.append(m)
    return valid, invalid


def _wa_status(meeting, record, now, group):
    stored = record.get('status') if record else None
    if stored in _WA_FINAL:
        return _WA_FINAL[stored]
    if stored not in _WA_PENDING:
        return 'Unavailable'
    # The existing DB keys attendance by course + date, not schedule ID.
    # For two sessions on one day, the shared status becomes actionable only
    # when all those sessions have ended. Never silently overwrite a record.
    ends = [_wa_minutes(m['end_time']) for m in group]
    if any(_wa_minutes(m['start_time']) is None or e is None or e <= _wa_minutes(m['start_time']) for m, e in zip(group, ends)):
        return 'Unavailable'
    due = datetime.combine(date.fromisoformat(meeting['date']), time.min) + timedelta(minutes=max(ends))
    return 'Unverified' if now >= due else 'Upcoming'


def _wa_slot_start(minute):
    """Group exact start times into a regular 40-minute display interval."""
    return (minute // 40) * 40


def _wa_slots(meetings):
    starts = [_wa_minutes(m['start_time']) for m in meetings]
    ends = [_wa_minutes(m['end_time']) for m in meetings]
    starts = [v for v in starts if v is not None]
    ends = [v for v in ends if v is not None]
    lo = _wa_slot_start(min([1080] + starts))
    hi = max([1320] + ends + [v + 1 for v in starts])
    hi = ((hi + 39) // 40) * 40
    # Last value is an end boundary, not a class row.
    return list(range(lo, hi + 1, 40))


def page_weekly_attendance(dependencies):
    """Weekly attendance: five-day start-slot timetable, read/write on due cards only."""

    db, ctk = dependencies['db'], dependencies['ctk']
    clock = dependencies['datetime']
    date_class = dependencies['date']
    show_page = dependencies['show_page']
    start, end = semester_bounds(dependencies)
    p = dependencies['scroll_page'](fixed=True)
    # Native Tk controls inside the existing CTk scroll page: no extra packages.
    style = _attendance_navigation_style(ctk)
    dark, bg, panel, line, fg, muted, header, inactive, today_bg, label, btn = style
    palettes = {
        # (dark card, light card, accent for strip/border/chip, label)
        'Present': ('#154A36', '#D4EBD1', '#A2D99B', 'PRESENT'),
        'Absent': ('#652B33', '#F5C1CE', '#EE95AB', 'ABSENT'),
        'Unverified': ('#67401F', '#F2DDBF', '#E9C695', 'UNVERIFIED'),
        'Upcoming': ('#354254', '#D0F2F2', '#9ADFDF', 'UPCOMING'),
        'Unavailable': ('#354254', '#CBC7D6', '#AEA7C3', 'UNAVAILABLE'),
    }
    def palette(status):
        d, l, accent, text = palettes[status]
        return (d if dark else l), ('#FFFFFF' if dark else '#3F3A4A'), accent, text
    root = tk.Frame(p, bg=bg)
    root.pack(fill='both', expand=True, padx=4, pady=4)
    _attendance_subpage_header(root, 'Weekly Attendance',
        'Review your weekly classes and confirm attendance after class ends.', show_page, style)
    if end < start:
        label(root, 'Invalid semester dates. Ask the project maintainer to correct the semester configuration.', 12, True, anchor='w').pack(fill='x')
        return
    target = dependencies.pop('weekly_target_date', date_class.today())
    state = {'week': _wa_week(target, start, end), 'timer': None, 'signature': None, 'dialog': None}
    legend = tk.Frame(root, bg=bg); legend.pack(fill='x', pady=(0, 5))
    for status in ('Present', 'Absent', 'Unverified', 'Upcoming'):
        _, _, accent, text = palette(status)
        label(legend, text.title(), 9, True, '#3F3A4A', accent, padx=8, pady=3).pack(side='left', padx=(0, 5))
    label(legend, '40-minute start slots  •  Select Unverified to confirm', 9, color=muted).pack(side='right')
    notice = label(root, '', 10, color=muted, anchor='w', justify='left')
    notice.pack(fill='x', pady=(0, 5))
    nav = tk.Frame(root, bg=bg); nav.pack(fill='x', pady=(0, 5))
    period = label(nav, size=12, bold=True, anchor='w')
    def move(delta):
        candidate = state['week'] + timedelta(days=7*delta)
        if _wa_monday(start) <= candidate <= _wa_monday(end):
            state['week'] = candidate; draw()
    def go_today():
        state['week'] = _wa_week(date_class.today(), start, end); draw()
    nxt = btn(nav, 'Next Week ›', lambda: move(1)); nxt.pack(side='right', padx=(3, 0))
    btn(nav, 'Go To Today', go_today, True).pack(side='right', padx=3)
    prev = btn(nav, '‹ Previous Week', lambda: move(-1)); prev.pack(side='right', padx=3)
    period.pack(side='left', fill='x', expand=True, padx=(0, 8))
    # This is a start-slot table, not a duration-proportional timeline.
    grid_line = '#334155' if dark else '#EBE8EF'
    ruler_bg = '#26364D' if dark else '#EFEDF3'
    board = _attendance_viewport(root, grid_line, horizontal=True)
    def key(m): return m['course_id'], m['date']
    def snapshot():
        meetings, invalid = _wa_meetings(state['week'], start, end, dependencies)
        records = {(r['course_id'], r['meeting_date']): r for r in db.get_attendance()}
        groups = {}
        for m in meetings + invalid: groups.setdefault(key(m), []).append(m)
        now = clock.now()
        statuses = [_wa_status(m, records.get(key(m)), now, groups[key(m)]) for m in meetings]
        sig = (date_class.today(), [(tuple(sorted(m.items())), s) for m, s in zip(meetings, statuses)], invalid)
        return meetings, invalid, groups, statuses, sig
    def open_confirm(meeting):
        if state['dialog'] is not None:
            state['dialog'].lift(); return
        dlg = tk.Toplevel(root); state['dialog'] = dlg
        dlg.title('Confirm Attendance'); dlg.configure(bg=panel); dlg.resizable(False, False)
        dlg.transient(root.winfo_toplevel())
        def close():
            state['dialog'] = None
            try: dlg.grab_release()
            except tk.TclError: pass
            dlg.destroy()
        dlg.protocol('WM_DELETE_WINDOW', close); dlg.bind('<Escape>', lambda e: close())
        label(dlg, 'Confirm Attendance', 17, True, background=panel, anchor='w').pack(fill='x', padx=20, pady=(17, 5))
        label(dlg, meeting['course_name'], 13, True, background=panel, wraplength=350, justify='left', anchor='w').pack(fill='x', padx=20)
        label(dlg, f"{meeting['date']}  •  {meeting['start_time']}–{meeting['end_time']}", 10, color=muted, background=panel, anchor='w').pack(fill='x', padx=20, pady=(4, 6))
        _, _, groups, _, _ = snapshot()
        if len(groups.get(key(meeting), [])) > 1:
            label(dlg, 'All sessions of this course on this date share one attendance record.', 10, background=panel, wraplength=350, justify='left', anchor='w').pack(fill='x', padx=20, pady=4)
        label(dlg, 'Your choice is final and cannot be changed after saving.', 10, True, color=fg, background=panel, wraplength=350, justify='left', anchor='w').pack(fill='x', padx=20, pady=(4, 12))
        def save(choice):
            try:
                # Recheck the actual schedule, semester and current status at commit time.
                fresh_start, fresh_end = semester_bounds(dependencies)
                fresh, bad = _wa_meetings(_wa_monday(date.fromisoformat(meeting['date'])), fresh_start, fresh_end, dependencies)
                group = [m for m in fresh + bad if key(m) == key(meeting)]
                rec = db.get_attendance_record(*key(meeting))
                if meeting not in fresh or _wa_status(meeting, rec, clock.now(), group) != 'Unverified':
                    messagebox.showwarning('Attendance changed', 'This class is no longer available for confirmation.', parent=dlg)
                    close(); draw(); return
                db.save_attendance(*key(meeting), choice)
                result = db.get_attendance_record(*key(meeting))
                if not result or _WA_FINAL.get(result['status']) != choice:
                    messagebox.showwarning('Attendance changed', 'The record was not saved with that status. The timetable will refresh.', parent=dlg)
                close(); draw()
            except (sqlite3.Error, OSError, ValueError) as exc:
                messagebox.showerror('Save failed', f'Attendance was not confirmed.\n{exc}', parent=dlg)
        actions = tk.Frame(dlg, bg=panel); actions.pack(fill='x', padx=20, pady=(0, 16))
        for text, choice, color in [('Absent', 'Absent', '#EE95AB'), ('Present', 'Present', '#A2D99B')]:
            b = btn(actions, text, lambda v=choice: save(v), True); b.configure(bg=color, activebackground=color, fg='#3F3A4A', activeforeground='#3F3A4A'); b.pack(side='left', fill='x', expand=True, padx=(0, 5))
        cancel = btn(actions, 'Cancel', close); cancel.pack(side='right')
        dlg.update_idletasks()
        owner = root.winfo_toplevel(); x = owner.winfo_rootx() + (owner.winfo_width()-dlg.winfo_reqwidth())//2; y = owner.winfo_rooty() + (owner.winfo_height()-dlg.winfo_reqheight())//2
        dlg.geometry(f'+{max(0,x)}+{max(0,y)}'); dlg.grab_set(); cancel.focus_set()
    def draw(data=None):
        meetings, invalid, groups, statuses, sig = data or snapshot()
        state['signature'] = sig
        ws = state['week']; we = ws + timedelta(days=6)
        week_no = (ws - _wa_monday(start)).days//7 + 1
        period.configure(text=f"Week {week_no}  |  {max(ws,start):%d %b} – {min(we,end):%d %b %Y}")
        prev.configure(state='normal' if ws > _wa_monday(start) else 'disabled')
        nxt.configure(state='normal' if ws < _wa_monday(end) else 'disabled')
        warnings = []
        if not meetings: warnings.append('No classes scheduled for this week.')
        if invalid: warnings.append(f'{len(invalid)} invalid class schedule(s) hidden. Check Course Management.')
        if any(len(g)>1 for g in groups.values()): warnings.append('Same course + date shares one attendance record.')
        if not start <= date_class.today() <= end: warnings.append('Today is outside the semester; Go To Today opens the nearest academic week.')
        notice.configure(text='  •  '.join(warnings) if warnings else 'Confirmed attendance is locked. Upcoming classes cannot be confirmed.')
        for row in range(board.grid_size()[1]): board.grid_rowconfigure(row, minsize=0, weight=0, uniform="")
        for child in board.winfo_children(): child.destroy()
        board.grid_columnconfigure(0, weight=0, minsize=66)
        for i in range(1,6): board.grid_columnconfigure(i, weight=1, uniform='weekday', minsize=145)
        label(board, 'TIME', 10, True, color=muted, background=ruler_bg, pady=5).grid(row=0,column=0,sticky='nsew',padx=(1,0),pady=(1,0))
        # Equal-height 40-minute start slots; actual times remain on the cards.
        slots = _wa_slots(meetings)
        cards = {}
        for m, s in zip(meetings, statuses): cards.setdefault((date.fromisoformat(m['date']).weekday(), _wa_slot_start(_wa_minutes(m['start_time']))), []).append((m,s))
        for i, day in enumerate(_WA_DAYS):
            d = ws + timedelta(days=i); in_sem = start <= d <= end
            day_bg = today_bg if d == date_class.today() and in_sem else header if in_sem else inactive
            label(board, f'{day}\n{d:%d %b}' + ('  • Today' if d == date_class.today() and in_sem else ''), 10, True, background=day_bg, pady=3).grid(row=0,column=i+1,sticky='nsew',padx=(1,0),pady=(1,0))
        for row, minute in enumerate(slots[:-1], 1):
            board.grid_rowconfigure(row, minsize=68, weight=1, uniform="time_slot")
            label(board, f'{minute//60:02d}:{minute%60:02d}', 10, False, color=muted, background=ruler_bg, anchor='n', pady=3).grid(row=row,column=0,sticky='nsew',padx=(1,0),pady=(1,0))
            for i in range(5):
                d = ws + timedelta(days=i); in_sem = start <= d <= end
                cell = tk.Frame(board, bg=panel if in_sem else inactive)
                cell.grid(row=row,column=i+1,sticky='nsew',padx=(1,0),pady=(1,0))
                if row == 1 and not any(k[0]==i for k in cards):
                    label(cell, 'No class' if in_sem else 'Outside semester', 9, color=muted, background=cell['bg'], wraplength=95, pady=10).pack(fill='x')
                for m, status in cards.get((i, minute), []):
                    card_bg, card_fg, accent, status_text = palette(status)
                    tile = tk.Frame(cell,bg=card_bg,highlightthickness=1,highlightbackground=accent)
                    tile.pack(fill='both', expand=True, padx=2, pady=1)
                    strip = tk.Frame(tile,bg=accent,width=4); strip.pack(side='left',fill='y')
                    inner = tk.Frame(tile,bg=card_bg); inner.pack(side='left',fill='both',expand=True,padx=6,pady=2)
                    inner.grid_columnconfigure(0, weight=1)
                    inner.grid_rowconfigure(2, weight=1)
                    tk.Label(inner, text=f"{m['start_time']} – {m['end_time']}", font=('Segoe UI',-12), fg=card_fg, bg=card_bg, anchor='w', padx=0, pady=0, bd=0).grid(row=0,column=0,sticky='ew')
                    tk.Label(inner,text=m['course_name'],font=('Segoe UI',-13,'bold'),fg=card_fg,bg=card_bg,anchor='w',justify='left',wraplength=165,padx=0,pady=0,bd=0).grid(row=1,column=0,sticky='ew')
                    if status == 'Unverified':
                        action = tk.Button(inner,text=status_text+'  ›',command=lambda m=m:open_confirm(m),font=('Segoe UI',-13,'bold'),fg='#3F3A4A',bg=accent,activebackground='#DDB47B',activeforeground='#3F3A4A',relief='flat',bd=0,padx=8,pady=3,cursor='hand2',takefocus=True)
                        action.grid(row=3,column=0,sticky='ew',pady=(2,0))
                    else:
                        tk.Label(inner,text=status_text,font=('Segoe UI',-13,'bold'),fg='#3F3A4A',bg=accent,padx=8,pady=2,bd=0).grid(row=3,column=0,sticky='ew',pady=(2,0))
        # End marker only: no artificial one-minute or trailing empty class row.
        last = slots[-1]
        row = len(slots)
        label(board, f'{last//60:02d}:{last%60:02d}', 9, color=muted, background=ruler_bg, pady=1).grid(row=row,column=0,sticky='nsew',padx=(1,0),pady=(1,0))
        for i in range(1,6):
            tk.Frame(board, bg=grid_line, height=1).grid(row=row,column=i,sticky='nsew',padx=(1,0),pady=(1,0))
        board._refresh_viewport()
    def tick():
        state['timer'] = None
        try:
            data = snapshot()
            if state['dialog'] is None and data[-1] != state['signature']: draw(data)
        finally:
            if root.winfo_exists(): state['timer'] = root.after(15000,tick)
    def cleanup(event):
        if event.widget is root and state['timer'] is not None:
            try: root.after_cancel(state['timer'])
            except tk.TclError: pass
            state['timer'] = None
    root.bind('<Destroy>',cleanup,add='+')
    draw(); state['timer'] = root.after(15000,tick)


# ==========================================
# REGISTRATION
# ==========================================

def register_attendance_pages(dependencies):

    return {
        "Attendance Management": lambda: page_attendance(dependencies),
        "Attendance Log": lambda: page_attendance_log(dependencies),
        "Weekly Attendance": lambda: page_weekly_attendance(dependencies)
    }
