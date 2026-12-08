"""Read-only weekly timetable — Member 6."""
from datetime import date, datetime, timedelta
import customtkinter as ctk
import db_manager as db
from db_manager import WEEKDAYS

def render_schedule_page(content, page_header):
    """Read-only, minute-positioned weekly timetable."""
    import tkinter as tk
    from tkinter import font as tkfont
    p = ctk.CTkFrame(content, fg_color="transparent")
    p.pack(fill="both", expand=True, padx=18, pady=5)
    page_header(p, "Schedule", "Weekly timetable from Course Management.")
    monday = date.today() - timedelta(days=date.today().weekday())
    # Pastel theme: Monday through Friday (header top, header base, class fill).
    # Header base = pastel palette colour; header top = same colour tinted lighter;
    # class fill = the same hue 2-3 tones DEEPER, so row 1 (day header) is always
    # lighter than every class row below it.
    day_palette = [("#F8E1E6", "#F2C9D1", "#EAA8B5"),   # Monday    (rose)
                   ("#E2E0E8", "#CBC7D6", "#B5AFC5"),   # Tuesday   (lavender)
                   ("#E5F8F8", "#D0F2F2", "#B0E9E9"),   # Wednesday (aqua)
                   ("#E7F4E6", "#D4EBD1", "#B9DFB5"),   # Thursday  (mint)
                   ("#F8ECDC", "#F2DDBF", "#EBCB9D")]   # Friday    (peach)
    rows = []
    for s in db.get_all_course_schedules():
        try:
            a = datetime.strptime(s["start_time"], "%H:%M")
            b = datetime.strptime(s["end_time"], "%H:%M")
            start, end = a.hour*60+a.minute, b.hour*60+b.minute
            if s["day"] in WEEKDAYS and end > start:
                rows.append((s, start, end))
        except (ValueError, TypeError):
            continue
    axis_start = min([1080] + [a for _, a, _ in rows])
    axis_end = max([1320] + [b for _, _, b in rows])
    axis_start = (axis_start//40)*40
    axis_end = min(1440, ((axis_end+39)//40)*40)
    header, left = 46, 58
    span = axis_end-axis_start
    min_height = int(header + span * 0.90 + 24)
    dark = ctk.get_appearance_mode() == "Dark"
    bg = "#182437" if dark else "#F5F5F5"
    ink = "#E5E7EB" if dark else "#3F3A4A"
    holder = ctk.CTkFrame(p, fg_color="transparent")
    holder.pack(fill="both", expand=True, padx=5, pady=(2, 5))
    canvas = tk.Canvas(holder, height=1, bg=bg, highlightthickness=0)
    scrollbar = tk.Scrollbar(holder, orient="vertical", command=canvas.yview)
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    def rounded(x1,y1,x2,y2,r,fill,outline=None,width=1):
        r=min(r,(x2-x1)/2,(y2-y1)/2)
        pts=[x1+r,y1,x2-r,y1,x2,y1,x2,y1+r,x2,y2-r,x2,y2,x2-r,y2,x1+r,y2,x1,y2,x1,y2-r,x1,y1+r,x1,y1]
        return canvas.create_polygon(pts,smooth=True,splinesteps=24,fill=fill,outline=outline or fill,width=width)
    def draw(event=None):
        canvas.delete("all")
        w=max(canvas.winfo_width(), 1)
        if w < 300: return
        h = canvas.winfo_height()
        if h < 2: return
        height = max(min_height, h)
        scale = (height-header-24)/span
        if height > h:
            if not scrollbar.winfo_ismapped(): scrollbar.pack(side="right", fill="y", before=canvas)
        elif scrollbar.winfo_ismapped():
            scrollbar.pack_forget()
            canvas.yview_moveto(0)
        canvas.configure(scrollregion=(0,0,w,height))
        col=(w-left-5)/5
        bottom=header+(axis_end-axis_start)*scale
        for i, day in enumerate(WEEKDAYS):
            x=left+i*col
            canvas.create_line(x,0,x,bottom,fill="#475569" if dark else "#DAD7E3")
            # Day-based satin gradient, clipped to rounded header.
            top, low, _ = day_palette[i]
            rgb1 = tuple(int(top[k:k+2], 16) for k in (1,3,5))
            rgb2 = tuple(int(low[k:k+2], 16) for k in (1,3,5))
            rounded(x+5,5,x+col-3,43,8,"#8190A0" if dark else "#D8D2DC")
            rounded(x+3,2,x+col-5,39,8,low,"#FFFFFF",2)
            import math
            for yy in range(4,38):
                t = (yy-4)/33
                shade = "#%02x%02x%02x" % tuple(round(a+(b-a)*t) for a,b in zip(rgb1,rgb2))
                dy = max(0, 10-yy, yy-31)
                inset = 8-math.sqrt(max(0,64-dy*dy))
                canvas.create_line(x+5+inset, yy, x+col-7-inset, yy, fill=shade)
            canvas.create_line(x+13,5,x+col-15,5,fill="#FFFFFF")
            d=monday+timedelta(days=i)
            canvas.create_text(x+col/2,20,text=f"{day}  {d.day:02d}",font=("Segoe UI",13,"bold"),fill="#3F3A4A",justify="center")
        for minute in range(axis_start,axis_end+1):
            offset=minute-axis_start
            if offset%40==0 or offset%20==0:
                y=header+offset*scale
                major=offset%40==0
                canvas.create_line(0 if major else left-12,y,w,y,fill=("#526176" if dark else "#D6D2DF") if major else ("#344256" if dark else "#E9E6EE"),width=1 if major else 0.6)
                if major:
                    canvas.create_text(left-8,y+2,text=f"{minute//60:02d}:{minute%60:02d}",anchor="ne",font=("Segoe UI",11),fill=ink)
        # All meetings on the same weekday share its color.
        for s,a,b in rows:
            day_index = WEEKDAYS.index(s["day"])
            x=left+day_index*col
            y=header+(a-axis_start)*scale
            y2=header+(b-axis_start)*scale
            x1,x2=x+4,x+col-5
            if y2-y>8:
                rounded(x1+2,y+4,x2+2,y2,9,"#A6A6A6" if dark else "#D5CFDB")
                rounded(x1,y+2,x2,y2-3,9,day_palette[day_index][2],"#FFFFFF",3)
            # Fit text to the real card height, centering the information block.
            available = y2-y-7
            text_width = max(20, int(col-24))
            lines = [s["course_name"], f'{s["start_time"]} – {s["end_time"]}',
                     f'Room {s.get("room") or "TBA"}']
            chosen = None
            for size in (14, 13, 12, 11, 10, 9, 8):
                fonts = [("Segoe UI", size, "bold"), ("Segoe UI", size), ("Segoe UI", size)]
                ids = [canvas.create_text(x1+7, 0, text=line, anchor="nw", width=text_width,
                       font=font, fill="#3F3A4A") for line,font in zip(lines,fonts)]
                heights = [canvas.bbox(item)[3]-canvas.bbox(item)[1] for item in ids]
                if sum(heights) <= available:
                    chosen = (ids, heights)
                    break
                for item in ids: canvas.delete(item)
            if chosen is None:
                # Short meetings retain as much information as fits; no text spills out.
                ids, heights = [], []
                for line, weight in zip(lines, ("bold", "normal", "normal")):
                    font = tkfont.Font(root=canvas, family="Segoe UI", size=8, weight=weight)
                    while line and font.measure(line) > text_width:
                        line = line[:-1]
                    item = canvas.create_text(x1+7, 0, text=line, anchor="nw",
                                              font=("Segoe UI",8,weight), fill="#3F3A4A")
                    bounds = canvas.bbox(item)
                    ht = bounds[3]-bounds[1] if bounds else 0
                    if sum(heights)+ht > available:
                        canvas.delete(item)
                        break
                    ids.append(item); heights.append(ht)
                chosen = (ids, heights)
            ids, heights = chosen
            ty = y+2+max(0,(available-sum(heights))/2)
            for item, ht in zip(ids, heights):
                canvas.coords(item,x1+7,ty)
                ty += ht
    canvas.bind("<Configure>",draw)
    canvas.after_idle(draw)
