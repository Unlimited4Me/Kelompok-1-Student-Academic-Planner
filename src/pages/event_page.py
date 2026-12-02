"""Event Management — Member 4."""
import sqlite3
import tkinter as tk
from tkinter import messagebox
from datetime import datetime
import customtkinter as ctk
from tkcalendar import Calendar
from PIL import Image, ImageDraw

def _event_liquid_button(parent, text, accent, dark_color, command, selected=False, width=170, height=48, background="#FAF8F5"):
    """Outline when inactive; locally rendered dark liquid when selected."""
    from PIL import ImageTk, ImageColor, ImageFilter
    from tkinter import font as tkfont
    import math
    cv = tk.Canvas(parent, width=width, height=height, bg=background,
                   highlightthickness=0, bd=0, cursor="hand2", takefocus=1)
    cv._event_filter_label = text
    state = {"selected": selected, "hover": False, "focus": False}
    cv._event_filter_state = state
    font = tkfont.Font(family="Segoe UI", size=11, weight="bold")
    rgb = ImageColor.getrgb(accent)
    base = ImageColor.getrgb(dark_color)
    cache = {}
    def draw(event=None):
        w = max(1, cv.winfo_width())
        h = max(1, cv.winfo_height())
        if w <= 1: w = width
        if h <= 1: h = height
        key = (w,h,state["selected"],state["hover"] or state["focus"])
        if key not in cache:
            S=2; W,H=w*S,h*S
            active,hover=key[2:]
            img=Image.new("RGBA",(W,H)); mask=Image.new("L",(W,H))
            bounds=(2*S,2*S,W-3*S,H-4*S)
            radius=12*S
            ImageDraw.Draw(mask).rounded_rectangle(bounds,radius=radius,fill=255)
            if active:
                shadow=mask.filter(ImageFilter.GaussianBlur(2*S)).point(lambda v:int(v*.17))
                layer=Image.new("RGBA",(W,H),accent); layer.putalpha(shadow); img.alpha_composite(layer)
                surface=Image.new("RGBA",(W,H)); d=ImageDraw.Draw(surface)
                for y in range(H):
                    t=y/max(1,H-1); a=(15,14,19)
                    d.line((0,y,W,y), fill=tuple(round(a[i]*(1-t)+base[i]*t) for i in range(3))+(255,))
                waves=Image.new("RGBA",(W,H)); wd=ImageDraw.Draw(waves)
                for offset,thick,opacity in [(0,.18,110),(.075,.08,160),(.12,.025,195)]:
                    pts=[(x,H*(.92+offset-.23*math.sin(x/max(1,W)*math.pi*1.75+.5)-.1*math.sin(x/max(1,W)*math.pi*2.8))) for x in range(0,W+4,4)]
                    wd.line(pts,fill=rgb+(opacity,),width=max(1,int(H*thick)),joint="curve")
                surface=Image.alpha_composite(surface,waves.filter(ImageFilter.GaussianBlur(.75*S)))
                if hover: surface=Image.alpha_composite(surface,Image.new("RGBA",(W,H),rgb+(30,)))
                surface.putalpha(mask); img.alpha_composite(surface)
            else:
                fill=tuple(round(255*(.91 if hover else 1)+v*(.09 if hover else 0)) for v in rgb)
                layer=Image.new("RGBA",(W,H),fill+(255,)); layer.putalpha(mask); img.alpha_composite(layer)
            ImageDraw.Draw(img).rounded_rectangle(bounds,radius=radius,outline=accent,width=(2 if hover or active else 1)*S)
            if len(cache)>16: cache.clear()
            cache[key]=ImageTk.PhotoImage(img.resize((w,h),Image.Resampling.LANCZOS))
        cv.delete("all"); cv.create_image(0,0,anchor="nw",image=cache[key]); cv._event_photo=cache[key]
        caption=text
        if state["selected"] and not text.startswith("+"): caption="✓ "+caption
        # Keep labels legible at minimum window width.
        font.configure(size=11)
        while font.measure(caption)>w-16 and font.cget("size")>8: font.configure(size=font.cget("size")-1)
        cv.create_text(w/2,h/2-1,text=caption,font=font,fill="#FFF7F2" if state["selected"] else dark_color)
    def set_selected(value):
        state["selected"]=bool(value); draw()
    cv.set_selected=set_selected
    def set_state(k,v):
        state[k]=v; draw()
    cv.bind("<Configure>",draw)
    for event,k,v in [("<Enter>","hover",True),("<Leave>","hover",False),("<FocusIn>","focus",True),("<FocusOut>","focus",False)]:
        cv.bind(event,lambda e,k=k,v=v:set_state(k,v))
    for event in ("<Button-1>","<Return>","<space>"):
        cv.bind(event,lambda e:command())
    draw()
    return cv


def build_event_page(
    *,
    db,
    app,
    scroll_page,
    page_header,
    card,
    button,
    date_input_ok,
    time_input_ok,
    fmt_date,
    show_page,
):
    """Build the redesigned Event Management page with category cards and modal form."""
    p = scroll_page()
    page_header(p, "Event Management", "Monitor and manage your event agendas")

    # Category filter tiles, matching the supplied reference layout.
    filter_area = ctk.CTkFrame(p, fg_color="transparent")
    filter_area.pack(fill="x", padx=5, pady=(8, 18))
    ctk.CTkLabel(filter_area, text="Category Filter", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=8, pady=(0, 6))

    active_filter = {"value": "All"}
    filter_buttons = {}
    filter_colors = {
        "All": ("#3879D9", "#0C1E39"),
        "Official": ("#9A59D1", "#281538"),
        "Personal": ("#35A675", "#0C2D23"),
        "Past Event": ("#8D98A5", "#25292F"),
    }
    # Resolve the surrounding CTk surface so canvas edges blend with the page.
    surface = p._apply_appearance_mode(p.cget("fg_color"))
    if surface == "transparent": surface = "#FAF8F5"
    tiles = ctk.CTkFrame(filter_area, fg_color="transparent")
    tiles.pack(fill="x", padx=8, pady=(0, 2))
    for i, (key, (accent, dark_color)) in enumerate(filter_colors.items()):
        tiles.grid_columnconfigure(i, weight=1, uniform="filter_tiles")
        label = key.upper() + (" EVENT" if key != "Past Event" else "")
        tile = _event_liquid_button(tiles, label, accent, dark_color,
                                    lambda k=key: select_filter(k),
                                    selected=(key=="All"), height=52, width=135, background=surface)
        tile.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else 6, 0 if i == 3 else 6))
        filter_buttons[key] = tile

    add_button = _event_liquid_button(p, "+ Add Event", "#D09B43", "#38230D",
                                     lambda: open_event_dialog(), selected=True,
                                     width=176, height=46, background=surface)
    add_button.pack(anchor="w", padx=8, pady=(10, 22))

    cards_area = ctk.CTkFrame(p, fg_color="transparent")
    cards_area.pack(fill="both", expand=True, padx=5, pady=(12, 10))

    def select_filter(key):
        active_filter["value"] = key
        for name, btn in filter_buttons.items():
            btn.set_selected(name == key)
        render_events()

    def event_countdown(event):
        try:
            event_start = datetime.strptime(
                (event.get("start_date") or "") + " " + (event.get("start_time") or "00:00"),
                "%Y-%m-%d %H:%M",
            )
            delta = event_start - datetime.now()
            if delta.total_seconds() <= 0:
                return "Started / in progress"
            return f"{delta.days}d {delta.seconds // 3600}h {((delta.seconds % 3600) // 60)}m remaining"
        except (ValueError, TypeError):
            return "Countdown unavailable"

    def open_calendar(date_var, date_button, parent_popup):
        popup = ctk.CTkToplevel(parent_popup)
        popup.title("Select Date")
        popup.resizable(False, False)
        popup.transient(parent_popup)
        try:
            current = datetime.strptime(date_var.get(), "%Y-%m-%d")
        except (ValueError, TypeError):
            current = datetime.now()
        cal = Calendar(
            popup, selectmode="day", year=current.year, month=current.month, day=current.day,
            date_pattern="yyyy-mm-dd", background="#1F6AA5", foreground="white",
            bordercolor="#1F6AA5", headersbackground="#1F6AA5", headersforeground="white",
            selectbackground="#2563EB", selectforeground="white", normalbackground="#1F6AA5",
            normalforeground="white", weekendbackground="#174D78", weekendforeground="white",
            othermonthbackground="#153B5B", othermonthforeground="#AFC8DF",
        )
        cal.pack(padx=10, pady=10, fill="both", expand=True)
        def choose():
            selected = cal.selection_get()
            if selected:
                date_var.set(selected.strftime("%Y-%m-%d"))
                date_button.configure(text=fmt_date(date_var.get()))
            popup.destroy()
        ctk.CTkButton(popup, text="Select Date", command=choose, fg_color="#2563EB", hover_color="#1D4ED8").pack(pady=(0, 10))
        popup.update_idletasks()
        w, h = 300, 300
        x = date_button.winfo_rootx()
        y = date_button.winfo_rooty() + date_button.winfo_height()
        x = max(0, min(x, popup.winfo_screenwidth() - w - 10))
        y = max(0, min(y, popup.winfo_screenheight() - h - 50))
        popup.geometry(f"{w}x{h}+{x}+{y}")
        popup.grab_set()

    def open_event_dialog(event=None):
        is_edit = event is not None
        today = datetime.now().strftime("%Y-%m-%d")
        dialog = ctk.CTkToplevel(app)
        dialog.title("Modify Event" if is_edit else "Create New Event")
        dialog.geometry("680x710")
        dialog.minsize(640, 680)
        dialog.transient(app)
        dialog.grab_set()
        dialog.configure(fg_color=("#F3F5F8", "#111827"))

        outer = ctk.CTkFrame(dialog, corner_radius=16, fg_color=("#FFFFFF", "#182437"))
        outer.pack(fill="both", expand=True, padx=18, pady=(18, 24))
        ctk.CTkLabel(outer, text="Create New Event / Modify Event", font=("Segoe UI", 20, "bold")).pack(anchor="w", padx=20, pady=(18, 10))

        title_var = ctk.StringVar(value=event.get("title", "") if is_edit else "")
        category_var = ctk.StringVar(value=event.get("category", "Official") if is_edit else "Official")
        start_var = ctk.StringVar(value=event.get("start_date", today) if is_edit else today)
        end_var = ctk.StringVar(value=event.get("end_date", today) if is_edit else today)
        start_time_var = ctk.StringVar(value=event.get("start_time", "00:00") if is_edit else "00:00")
        end_time_var = ctk.StringVar(value=event.get("end_time", "00:00") if is_edit else "00:00")
        location_var = ctk.StringVar(value=event.get("location", "") if is_edit else "")
        desc_var = ctk.StringVar(value=event.get("description", "") if is_edit else "")

        def field_label(text):
            ctk.CTkLabel(outer, text=text, font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=20, pady=(6, 2))
        field_label("Event Name *")
        title_entry = ctk.CTkEntry(outer, placeholder_text="Enter event name", height=34)
        title_entry.pack(fill="x", padx=20)
        title_entry.insert(0, title_var.get())

        field_label("Category *")
        category_row = ctk.CTkFrame(outer, fg_color="transparent")
        category_row.pack(fill="x", padx=20, pady=2)
        category_buttons = {}
        def update_category_buttons():
            for value, btn in category_buttons.items():
                selected = category_var.get() == value
                btn.configure(
                    fg_color=(("#7250C4" if value == "Official" else "#208568") if selected else ("#E8EDF5", "#344256")),
                    hover_color=("#7250C4" if value == "Official" else "#208568"),
                    text_color="white" if selected else ("#263447", "#E2E8F0"),
                    text=("✓ " if selected else "") + value,
                    border_width=(2 if selected else 0),
                    border_color="#DCECF8",
                )
        def category_choice(value):
            btn = ctk.CTkButton(
                category_row, text=value, width=115, height=32, corner_radius=16,
                fg_color="#344256", hover_color="#45566E", text_color="white",
                command=lambda v=value: (category_var.set(v), update_category_buttons()),
            )
            btn.pack(side="left", padx=(0, 8))
            category_buttons[value] = btn
        category_choice("Official")
        category_choice("Personal")
        update_category_buttons()
        field_label("Date * (multi-day events supported)")
        date_row = ctk.CTkFrame(outer, fg_color="transparent")
        date_row.pack(fill="x", padx=20)
        start_date_btn = ctk.CTkButton(date_row, text=fmt_date(start_var.get()), width=210, height=32, command=lambda: open_calendar(start_var, start_date_btn, dialog))
        start_date_btn.pack(side="left", padx=(0, 8))
        end_date_btn = ctk.CTkButton(date_row, text=fmt_date(end_var.get()), width=210, height=32, command=lambda: open_calendar(end_var, end_date_btn, dialog))
        end_date_btn.pack(side="left")

        def time_picker(time_var, time_button):
            picker = ctk.CTkToplevel(dialog)
            picker.title("Choose Time")
            picker.resizable(False, False)
            picker.transient(dialog)
            picker.grab_set()
            picker.geometry("310x450")
            panel = ctk.CTkFrame(picker, corner_radius=12)
            panel.pack(padx=12, pady=12, fill="both", expand=True)
            ctk.CTkLabel(panel, text="Choose hour and minute", font=("Segoe UI", 14, "bold")).pack(pady=(10, 6))
            current = time_var.get() or "00:00"
            hour_var = ctk.StringVar(value=current.split(":")[0])
            minute_var = ctk.StringVar(value=current.split(":")[1])
            choices = ctk.CTkFrame(panel, fg_color="transparent")
            choices.pack(padx=8, pady=4, fill="both", expand=True)
            ctk.CTkLabel(choices, text="Hour").grid(row=0, column=0, padx=5, pady=(0, 3))
            ctk.CTkLabel(choices, text="Minute").grid(row=0, column=1, padx=5, pady=(0, 3))
            hour_list = ctk.CTkScrollableFrame(choices, width=92, height=250)
            minute_list = ctk.CTkScrollableFrame(choices, width=92, height=250)
            hour_list.grid(row=1, column=0, padx=5, sticky="nsew")
            minute_list.grid(row=1, column=1, padx=5, sticky="nsew")
            choices.grid_columnconfigure((0, 1), weight=1)
            hour_buttons = {}
            minute_buttons = {}
            normal_color = "#344256"
            selected_color = "#1677C8"
            def set_choice(var, value, button_map):
                var.set(value)
                for button_value, button in button_map.items():
                    is_selected = button_value == value
                    button.configure(
                        fg_color=selected_color if is_selected else normal_color,
                        hover_color=selected_color if is_selected else "#42536B",
                        border_width=2 if is_selected else 0,
                        border_color="#B9E2FF"
                    )
            for h in range(24):
                val = f"{h:02d}"
                button = ctk.CTkButton(hour_list, text=val, width=70, height=30, corner_radius=6,
                    fg_color=normal_color, hover_color="#42536B", border_width=0,
                    command=lambda v=val: set_choice(hour_var, v, hour_buttons))
                hour_buttons[val] = button
                button.pack(fill="x", pady=1)
            for m in range(60):
                val = f"{m:02d}"
                button = ctk.CTkButton(minute_list, text=val, width=70, height=30, corner_radius=6,
                    fg_color=normal_color, hover_color="#42536B", border_width=0,
                    command=lambda v=val: set_choice(minute_var, v, minute_buttons))
                minute_buttons[val] = button
                button.pack(fill="x", pady=1)
            def scroll_to_current():
                try:
                    hour_list._parent_canvas.yview_moveto(int(hour_var.get()) / 24)
                    minute_list._parent_canvas.yview_moveto(int(minute_var.get()) / 60)
                except (AttributeError, ValueError):
                    pass
            picker.after(120, scroll_to_current)

            def apply_time():
                value = f"{hour_var.get()}:{minute_var.get()}"
                time_var.set(value)
                time_button.configure(text=value)
                picker.destroy()
            select_button = ctk.CTkButton(panel, text="Select", height=38, font=("Segoe UI", 13, "bold"), command=apply_time)
            select_button.pack(fill="x", padx=10, pady=(6, 12), side="bottom")
            picker.update_idletasks()
            px = dialog.winfo_rootx() + (dialog.winfo_width() - 310) // 2
            py = dialog.winfo_rooty() + (dialog.winfo_height() - 450) // 2
            picker.geometry(f"310x450+{max(0, px)}+{max(0, py)}")

        field_label("Start Time *")
        start_time_btn = ctk.CTkButton(outer, text=start_time_var.get(), width=210, height=32, command=lambda: time_picker(start_time_var, start_time_btn))
        start_time_btn.pack(anchor="w", padx=20)
        field_label("End Time *")
        end_time_btn = ctk.CTkButton(outer, text=end_time_var.get(), width=210, height=32, command=lambda: time_picker(end_time_var, end_time_btn))
        end_time_btn.pack(anchor="w", padx=20)

        field_label("Location *")
        location_entry = ctk.CTkEntry(outer, placeholder_text="Enter event location")
        location_entry.pack(fill="x", padx=20)
        location_entry.insert(0, location_var.get())
        field_label("Description")
        description_entry = ctk.CTkTextbox(outer, height=72, wrap="word")
        description_entry.pack(fill="x", padx=20)
        if desc_var.get():
            description_entry.insert("1.0", desc_var.get())

        def save_dialog_event():
            nm = title_entry.get().strip()
            sd, ed = start_var.get().strip(), end_var.get().strip()
            a, b = start_time_var.get().strip(), end_time_var.get().strip()
            location = location_entry.get().strip()
            description = description_entry.get("1.0", "end-1c").strip()
            if not nm or not date_input_ok(sd) or not date_input_ok(ed) or ed < sd or not time_input_ok(a) or not time_input_ok(b) or not location:
                messagebox.showwarning("Validation", "Complete all required fields and use valid dates/times. End date cannot be before start date.", parent=dialog)
                return
            if sd == ed and b <= a:
                messagebox.showwarning("Validation", "End time must be later than start time.", parent=dialog)
                return
            try:
                if is_edit:
                    db.update_event(event["event_id"], nm, category_var.get(), sd, ed, a, b, location, description)
                else:
                    db.save_event(nm, category_var.get(), sd, ed, a, b, location, description)
            except (sqlite3.Error, OSError, ValueError) as exc:
                messagebox.showerror("Save failed", str(exc), parent=dialog)
                return
            dialog.destroy()
            render_events()

        buttons_row = ctk.CTkFrame(outer, fg_color="transparent")
        buttons_row.pack(fill="x", padx=20, pady=(8, 22))
        buttons_row.grid_columnconfigure((0, 1), weight=1, uniform="dialog_actions")
        ctk.CTkButton(buttons_row, text="Save Events", height=36, corner_radius=14, fg_color="#111111", hover_color="#333333", command=save_dialog_event).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        ctk.CTkButton(buttons_row, text="Cancel", height=36, corner_radius=14, fg_color="#64748B", hover_color="#475569", command=dialog.destroy).grid(row=0, column=1, sticky="ew", padx=(5, 0))
        dialog.update_idletasks()
        x = app.winfo_rootx() + (app.winfo_width() - dialog.winfo_width()) // 2
        y = app.winfo_rooty() + (app.winfo_height() - dialog.winfo_height()) // 2
        dialog.geometry(f"+{max(0,x)}+{max(0,y)}")
        dialog.update_idletasks()
        title_entry.focus_set()

    def is_event_past(item):
        try:
            end_dt = datetime.strptime(
                f"{item.get('end_date')} {item.get('end_time') or '23:59'}",
                "%Y-%m-%d %H:%M",
            )
            return end_dt < datetime.now()
        except (ValueError, TypeError):
            return db.event_is_past(item)

    def show_details(item):
        messagebox.showinfo(
            item.get("title", "Event Details"),
            f"{item.get('category', '')}\n"
            f"{fmt_date(item.get('start_date'))} – {fmt_date(item.get('end_date'))}\n"
            f"{item.get('start_time', '')} – {item.get('end_time', '')}\n"
            f"{item.get('location', '')}\n\n"
            f"{item.get('description', '')}",
            parent=app,
        )

    def render_events():
        for child in cards_area.winfo_children():
            child.destroy()
        chosen = active_filter["value"]
        events = db.get_events()
        shown = 0
        for e in events:
            past = is_event_past(e)
            if chosen == "Official" and (past or e.get("category") != "Official"):
                continue
            if chosen == "Personal" and (past or e.get("category") != "Personal"):
                continue
            if chosen == "Past Event" and not past:
                continue
            shown += 1
            row = ctk.CTkFrame(cards_area, corner_radius=10, border_width=1, border_color=("#BFC4CA", "#344256"), fg_color=("#FFFFFF", "#202A3A"))
            row.pack(fill="x", padx=8, pady=6)
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=12, pady=10)
            ctk.CTkLabel(info, text=e.get("title", ""), font=("Segoe UI", 14, "bold"), anchor="w").pack(anchor="w")
            description_text = (e.get("description") or "").strip()
            description_area = ctk.CTkFrame(info, fg_color="transparent")
            if description_text:
                compact = description_text.replace("\n", " ").strip()
                is_long = len(compact) > 150
                preview = compact[:150].rstrip() + "…" if is_long else compact
                desc_label = ctk.CTkLabel(description_area, text=preview, font=("Segoe UI", 11), anchor="w", justify="left", wraplength=850)
                desc_label.pack(anchor="w")
                if is_long:
                    expanded = {"value": False}
                    view_button = ctk.CTkButton(
                        description_area, text="View All", width=100, height=28, corner_radius=8,
                        font=("Segoe UI", 14, "bold"), fg_color="transparent",
                        hover_color=("#E5E7EB", "#344256"), text_color=("#256AA5", "#93C5FD"),
                    )
                    def toggle_description(label=desc_label, text=description_text, state=expanded, btn=view_button):
                        state["value"] = not state["value"]
                        if state["value"]:
                            label.configure(text=text, wraplength=850)
                            btn.configure(text="View Less")
                        else:
                            short = text.replace("\n", " ").strip()
                            label.configure(text=(short[:150].rstrip() + "…") if len(short) > 150 else short, wraplength=850)
                            btn.configure(text="View All")
                    view_button.configure(command=toggle_description)
                    view_button.pack(anchor="w", pady=(0, 1))
            ctk.CTkLabel(info, text=f"⌛  {fmt_date(e.get('start_date'))} – {fmt_date(e.get('end_date'))}, {e.get('start_time','')} – {e.get('end_time','')}     📍  {e.get('location','')}", anchor="w").pack(anchor="w", pady=(3, 1))
            # Countdown status: upcoming, ongoing, or past (dash for past).
            try:
                now = datetime.now()
                start_dt = datetime.strptime(f"{e.get('start_date')} {e.get('start_time') or '00:00'}", "%Y-%m-%d %H:%M")
                end_dt = datetime.strptime(f"{e.get('end_date')} {e.get('end_time') or '23:59'}", "%Y-%m-%d %H:%M")
                if past:
                    status_text = "-"
                elif start_dt <= now <= end_dt:
                    status_text = "Event sedang berlangsung"
                else:
                    delta = start_dt - now
                    days, rem = delta.days, delta.seconds
                    status_text = f"Dimulai dalam {days} hari, {rem // 3600} jam, {(rem % 3600) // 60} menit"
            except (ValueError, TypeError):
                status_text = "-" if past else "Countdown unavailable"
            ctk.CTkLabel(info, text=f"⏱  {status_text}", font=("Segoe UI", 12, "bold"), text_color=("#64748B", "#AFC0FF"), anchor="w").pack(anchor="w", pady=(4, 16))
            if description_text:
                description_area.pack(fill="x", anchor="w", pady=(1, 3))
            if past:
                tag_text, tag_color = "P Event", "#333333"
            elif e.get("category") == "Official":
                tag_text, tag_color = "O Event", "#713F12"
            else:
                tag_text, tag_color = "P Event", "#14532D"
            ctk.CTkLabel(info, text=tag_text, corner_radius=10, fg_color=tag_color, text_color="white", width=230, height=22, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(1, 0))
            actions = ctk.CTkFrame(row, fg_color="transparent")
            actions.pack(side="right", padx=12, pady=10)
            ctk.CTkButton(actions, text="Modify", width=75, height=30, corner_radius=14, fg_color="#326AC1", hover_color="#244B83", command=lambda item=e: open_event_dialog(item)).pack(pady=3)
            def delete_event(item=e):
                if messagebox.askyesno("Delete Event", f"Delete {item.get('title','this event')}?", parent=app):
                    try:
                        db.delete_event(item["event_id"])
                    except (sqlite3.Error, OSError, ValueError) as exc:
                        messagebox.showerror("Delete failed", str(exc), parent=app)
                        return
                    render_events()
            ctk.CTkButton(actions, text="Delete", width=75, height=30, corner_radius=14, fg_color="#A94F59", hover_color="#8F3E48", command=delete_event).pack(pady=3)
        if shown == 0:
            ctk.CTkLabel(cards_area, text="No events in this category yet.", text_color=("#64748B", "#94A3B8")).pack(pady=22)

    select_filter("All")
    return p

render_event_page = build_event_page
