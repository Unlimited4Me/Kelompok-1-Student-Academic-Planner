"""Dashboard — Member 5. Active renderer with the final data/priority logic."""
from tkinter import TclError
from datetime import date, datetime
from PIL import Image, ImageDraw
import customtkinter as ctk
import db_manager as db
from app_context import widen_scrollbar


# Pastel theme palette:
# F2C9D1 rose | CBC7D6 lavender | D0F2F2 aqua | F5F5F5 white-smoke
# F2ECD3 cream | F2DDBF peach | F5C1CE pink | D4EBD1 mint
WARNA = {
    "bg": "#F5F5F5",
    "kartu": "#FFFFFF",
    "garis": "#E3E0EA",
    "border": "#DDD9E5",
    "teks": "#3F3A4A",
    "teks_abu": "#6E6879",
    "past": "#4F4A6A",
    "ongoing": "#3F6B3A",
    "upcoming": "#2F6F73",
    "aksen": "#7A3F52",
}

WARNA_PRIORITAS = {
    "high": ("#F5C1CE", "#8E3A4F"),
    "medium": ("#F2DDBF", "#7F5A1E"),
    "low": ("#D4EBD1", "#3F6B3A"),
}

# Status text colours (kept for compatibility).
WARNA_STATUS = {
    "Past": WARNA["past"],
    "On Going": WARNA["ongoing"],
    "Upcoming": WARNA["upcoming"],
}

# Status cards (pill background, text): Past = lavender, On Going = mint,
# Upcoming = aqua. event_page.py / attendance_page.py use the same colours.
WARNA_STATUS_KARTU = {
    "Past": ("#CBC7D6", "#4F4A6A"),
    "On Going": ("#D4EBD1", "#3F6B3A"),
    "Upcoming": ("#D0F2F2", "#2F6F73"),
}

FONT_SANS = "Segoe UI"


class DashboardData:

    def __init__(self):
        self.waktu = datetime.now()
        self.hari_ini = self.waktu.strftime("%A")

    def greeting(self):
        jam = self.waktu.hour

        if 5 <= jam < 12:
            return "Good Morning!"
        elif 12 <= jam < 18:
            return "Good Afternoon!"
        else:
            return "Good Evening!"

    def ubah_waktu(self, waktu):
        return datetime.strptime(
            str(waktu).replace(".", ":"),
            "%H:%M"
        ).time()

    def jadwal_hari_ini(self):
        jadwal = []

        if self.hari_ini in ["Saturday", "Sunday"]:
            return jadwal

        for data in db.get_all_course_schedules():

            if data.get("day") == self.hari_ini:
                mulai = self.ubah_waktu(data["start_time"])
                selesai = self.ubah_waktu(data["end_time"])
                sekarang = self.waktu.time()

                if sekarang < mulai:
                    status = "Upcoming"
                elif sekarang < selesai:
                    status = "On Going"
                else:
                    status = "Past"

                jadwal.append({
                    "nama": data.get("course_name", "Unnamed Course"),
                    "mulai": data.get("start_time", ""),
                    "selesai": data.get("end_time", ""),
                    "ruang": data.get("room") or "TBA",
                    "sks": data.get("credits", 0),
                    "status": status
                })

        jadwal.sort(
            key=lambda x: self.ubah_waktu(x["mulai"])
        )

        return jadwal

    def daftar_tugas(self):
        tugas = []

        for data in db.get_tasks():
            if data.get("status") != "Completed":
                tugas.append(data)

        tugas.sort(
            key=lambda x: (
                {"high": 0, "medium": 1, "low": 2}.get(str(x.get("course_priority") or "").lower(), 3),
                x.get("deadline_date") or "9999-12-31",
                x.get("deadline_time") or ""
            )
        )

        return tugas

    def daftar_event(self):
        event = []

        for data in db.get_events():
            if not db.event_is_past(data):
                event.append(data)

        event.sort(
            key=lambda x: (
                x.get("start_date") or "9999-12-31",
                x.get("start_time") or ""
            )
        )

        return event


# ==================================================

class DashboardPage:

    def __init__(self, parent):

        self.parent = parent
        self.id_refresh = None


        # Fixed overview; long lists scroll inside their own sections.
        self.halaman = ctk.CTkFrame(
            parent,
            fg_color=WARNA["bg"],
            corner_radius=0
        )

        self.halaman.pack(
            fill="both",
            expand=True
        )

        self.buat_dashboard()
        self.refresh()

        # Perbarui setiap 30 detik
        self.id_refresh = self.halaman.after(
            30000, self.refresh_otomatis
        )


    # ----------------------------------
    # KOMPONEN UMUM
    # ----------------------------------

    # Judul section (dengan emoji kecil di kiri, kalau ada)
    def judul(self, parent, teks, ikon=None):

        baris = ctk.CTkFrame(parent, fg_color="transparent")
        baris.pack(fill="x", padx=24, pady=(12, 5))

        if ikon:
            ctk.CTkLabel(
                baris,
                text=ikon,
                font=("Segoe UI Emoji", 16),
                text_color=WARNA["teks"]
            ).pack(side="left", padx=(0, 10))

        ctk.CTkLabel(
            baris,
            text=teks,
            font=(FONT_SANS, 19, "bold"),
            text_color=WARNA["teks"]
        ).pack(side="left")

    # Area kartu yang bisa di-scroll ke samping
    def buat_area_horizontal(self, tinggi):

        area = ctk.CTkScrollableFrame(
            self.halaman,
            orientation="horizontal",
            height=tinggi,
            fg_color="transparent",
            corner_radius=0,
            scrollbar_button_color="#CBC7D6",
            scrollbar_button_hover_color="#B5AFC5"
        )
        widen_scrollbar(area, True)
        area.pack(fill="x", padx=24, pady=(0, 8))

        return area

    # ----------------------------------
    # FORMAT TEKS
    # ----------------------------------

    @staticmethod
    def format_tanggal(teks, dengan_tahun=True):

        try:
            tgl = datetime.strptime(str(teks), "%Y-%m-%d")
            return tgl.strftime(
                "%d %B %Y" if dengan_tahun else "%d %B"
            )
        except (ValueError, TypeError):
            return str(teks)

    @staticmethod
    def format_jam(teks):

        if not teks:
            return "-"

        try:
            jam = datetime.strptime(
                str(teks).replace(".", ":")[:5], "%H:%M"
            )
            return jam.strftime("%I.%M %p").replace("AM", "A.M").replace("PM", "P.M")
        except ValueError:
            return str(teks)

    # ----------------------------------
    # LAYOUT UTAMA
    # FR-DB-01
    # ----------------------------------

    def buat_dashboard(self):

        # Header
        self.header = ctk.CTkFrame(
            self.halaman,
            fg_color="transparent"
        )
        self.header.pack(fill="x", padx=24, pady=(12, 0))

        ctk.CTkLabel(
            self.header,
            text="DASHBOARD",
            font=(FONT_SANS, 26, "bold"),
            text_color=WARNA["teks"]
        ).pack(anchor="w")

        ctk.CTkLabel(
            self.header,
            text="Your academic overview",
            font=(FONT_SANS, 13),
            text_color=WARNA["teks_abu"]
        ).pack(anchor="w")

        banner = ctk.CTkFrame(self.header, fg_color="#E6DEF3", corner_radius=12,
                              border_width=1, border_color="#D7C9EB")
        banner.pack(fill="x", pady=(12, 2))
        ctk.CTkFrame(banner, width=5, corner_radius=2, fg_color="#A78CC8").place(
            relx=0, rely=0.5, x=8, anchor="w", relheight=0.68)
        self.greeting_label = ctk.CTkLabel(
            banner,
            text="",
            font=(FONT_SANS, 22, "bold"),
            text_color=WARNA["teks"]
        )
        self.greeting_label.pack(anchor="w", padx=24, pady=(6, 0))

        ctk.CTkLabel(
            banner,
            text="Here's your academic activity at a glance.",
            font=(FONT_SANS, 13),
            text_color="#665475"
        ).pack(anchor="w", padx=24, pady=(0, 7))

        # Today's Schedule
        self.judul(self.halaman, "Today's Schedule")

        self.area_jadwal = ctk.CTkScrollableFrame(
            self.halaman,
            fg_color=WARNA["kartu"],
            height=158,
            corner_radius=12,
            border_width=1,
            border_color=WARNA["border"]
        )
        self.area_jadwal.pack(fill="x", padx=24)

        # Upcoming Task
        self.judul(
            self.halaman, "Upcoming Tasks"
        )
        self.area_tugas = self.buat_area_horizontal(134)

        # Upcoming Event
        self.judul(
            self.halaman, "Upcoming Events"
        )
        self.area_event = self.buat_area_horizontal(106)

    # ----------------------------------
    # KARTU TUGAS
    # ----------------------------------

    @staticmethod
    def _ellipsize(text, font, width):
        """Single-line display preview; the stored title is never modified."""
        text = " ".join(str(text or "").split())
        if font.measure(text) <= width:
            return text
        while text and font.measure(text.rstrip() + "...") > width:
            text = text[:-1]
        return text.rstrip() + "..."

    def buat_kartu_tugas(self, parent, tugas):
        prioritas = str(tugas.get("course_priority") or "").strip()
        warna = WARNA_PRIORITAS.get(prioritas.lower(), ("#CBC7D6", "#4F4A6A"))
        kartu = ctk.CTkFrame(parent, width=330, height=124, corner_radius=14,
                             border_width=1, border_color=warna[0], fg_color="#FFFFFF")
        kartu.pack(side="left", padx=(0, 12), pady=3, anchor="n")
        kartu.pack_propagate(False)
        ctk.CTkFrame(kartu, height=4, corner_radius=2, fg_color=warna[0]).pack(
            side="bottom", fill="x", padx=10, pady=(0, 5))
        atas = ctk.CTkFrame(kartu, fg_color="transparent")
        atas.pack(fill="x", padx=10, pady=(7, 2))
        title_font = ctk.CTkFont(family=FONT_SANS, size=15, weight="bold")
        if prioritas:
            ctk.CTkLabel(atas, text=f"{prioritas.capitalize()} Priority",
                         font=(FONT_SANS, 10, "bold"), text_color=warna[1],
                         fg_color=warna[0], corner_radius=10, height=20,
                         width=90).pack(side="right", padx=(4, 0))
        ctk.CTkLabel(atas, text=self._ellipsize(tugas["title"], title_font, 199),
                     font=title_font, text_color=WARNA["teks"], anchor="w",
                     height=22).pack(side="left", fill="x", expand=True)
        detail_font = ctk.CTkFont(family=FONT_SANS, size=13)
        detail = [("📓", tugas.get("course_name") or "No course"),
                  ("📅", self.format_tanggal(tugas["deadline_date"])),
                  ("⏰", self.format_jam(tugas.get("deadline_time")))]
        for ikon, teks in detail:
            baris = ctk.CTkFrame(kartu, fg_color="transparent")
            baris.pack(fill="x", padx=10, pady=1)
            ctk.CTkLabel(baris, text=ikon, font=("Segoe UI Emoji", 12), width=22,
                         height=20, text_color=warna[1]).pack(side="left")
            ctk.CTkLabel(baris, text=self._ellipsize(teks, detail_font, 275),
                         font=detail_font, height=20, text_color=WARNA["teks"],
                         anchor="w").pack(side="left", padx=(4, 0))

    # ----------------------------------
    # KARTU EVENT
    # ----------------------------------

    @staticmethod
    def _event_icon(kind):
        """Draw legible monochrome icons independent of Windows emoji fonts."""
        image = Image.new("RGBA", (54, 54), (0, 0, 0, 0))
        draw = ImageDraw.Draw(image)
        color = "#7A3F52"
        if kind == "location":
            draw.ellipse((12, 5, 42, 35), fill=color)
            draw.polygon([(13, 25), (41, 25), (27, 49)], fill=color)
            draw.ellipse((21, 14, 33, 26), fill="#F2C9D1")
        else:
            draw.ellipse((6, 6, 48, 48), outline=color, width=5)
            draw.line([(27, 14), (27, 28), (36, 32)], fill=color, width=5, joint="curve")
        return ctk.CTkImage(light_image=image, dark_image=image, size=(18, 18))

    def buat_kartu_event(self, parent, event):
        """Read-only event card: compact date tile, title, location and time."""
        kartu = ctk.CTkFrame(parent, width=322, height=98, corner_radius=14,
                             border_width=1, border_color="#E5B2BD", fg_color="#F2C9D1")
        kartu.pack(side="left", padx=(0, 14), pady=4, anchor="n")
        kartu.pack_propagate(False)
        ctk.CTkFrame(kartu, width=4, height=1, corner_radius=2,
                     fg_color="#B9707F").pack(side="left", fill="y", padx=(8, 0), pady=7)
        date_tile = ctk.CTkFrame(kartu, width=72, height=1, corner_radius=10,
                                fg_color="#FFFFFF", border_width=1, border_color="#E5B2BD")
        date_tile.pack(side="left", padx=(8, 0), pady=6, fill="y")
        date_tile.pack_propagate(False)
        raw = event.get("start_date") or ""
        try:
            start = date.fromisoformat(str(raw))
        except (ValueError, TypeError):
            start = None
        try:
            end = date.fromisoformat(str(event.get("end_date") or raw))
        except (ValueError, TypeError):
            end = start
        month = start.strftime("%b") if start else "Date"
        day = start.strftime("%d") if start else "–"
        ctk.CTkLabel(date_tile, text=month, width=72, height=1,
                     font=(FONT_SANS, 12, "bold"), text_color="#7A3F52").pack(padx=2,pady=(4,0))
        ctk.CTkLabel(date_tile, text=day, width=72, height=1,
                     font=(FONT_SANS, 24, "bold"), text_color="#7A3F52").pack(padx=2,pady=(0,2))
        if start and end and end != start:
            suffix = end.strftime("%d %b %Y" if end.year != start.year else "%d %b")
            ctk.CTkLabel(date_tile, text="– "+suffix, width=72, height=1, wraplength=74,
                         font=(FONT_SANS, 10), text_color="#7A3F52").pack(padx=2,pady=(0,2))
        isi = ctk.CTkFrame(kartu, fg_color="transparent")
        isi.pack(side="left", fill="both", expand=True, padx=(12,12), pady=6)
        ctk.CTkLabel(isi, text=self._ellipsize(event.get("title") or "Event", ctk.CTkFont(family=FONT_SANS, size=16, weight="bold"), 198), width=198, height=1,
                     wraplength=198, justify="left", font=(FONT_SANS, 16, "bold"),
                     text_color=WARNA["teks"], anchor="w").pack(anchor="w",pady=(0,3))
        def info_row(icon, value):
            row = ctk.CTkFrame(isi, fg_color="transparent")
            row.pack(anchor="w", fill="x", pady=(0, 1))
            ctk.CTkLabel(row, text="", image=self._event_icon(icon), width=18,
                         height=18).pack(side="left", anchor="center")
            detail_font = ctk.CTkFont(family=FONT_SANS, size=13)
            ctk.CTkLabel(row, text=self._ellipsize(value, detail_font, 172),
                         height=20, justify="left", anchor="w", font=detail_font,
                         text_color=WARNA["teks"]).pack(side="left", padx=(5, 0))
        info_row("location", event.get("location") or "Location TBA")
        t1, t2 = event.get("start_time"), event.get("end_time")
        if t1 or t2:
            info_row("time", " – ".join(str(t) for t in (t1,t2) if t))

    # ----------------------------------
    # MENAMPILKAN DATA
    # ----------------------------------

    # Menampilkan jadwal
    def tampil_jadwal(self, data):

        for widget in self.area_jadwal.winfo_children():
            widget.destroy()

        if not data:
            ctk.CTkLabel(
                self.area_jadwal,
                text="No classes scheduled for today.",
                font=(FONT_SANS, 13),
                text_color=WARNA["teks_abu"]
            ).pack(pady=12)
            return

        for i, jadwal in enumerate(data):

            # Garis pemisah antar mata kuliah
            if i > 0:
                ctk.CTkFrame(
                    self.area_jadwal,
                    height=1,
                    fg_color=WARNA["garis"]
                ).pack(fill="x", padx=12)

            teks = (
                f'{jadwal["mulai"]} - {jadwal["selesai"]}'
                f'  |  Room {jadwal["ruang"]}'
                f'  |  {jadwal["sks"]} SKS'
            )

            baris = ctk.CTkFrame(
                self.area_jadwal,
                fg_color="transparent"
            )
            baris.pack(fill="x", padx=12, pady=(5, 5))
            baris.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                baris,
                text=jadwal["nama"],
                wraplength=460,
                justify="left",
                font=(FONT_SANS, 14, "bold"),
                height=22,
                text_color=WARNA["teks"],
                anchor="w"
            ).grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                baris,
                text=teks,
                wraplength=460,
                justify="left",
                font=(FONT_SANS, 12),
                height=18,
                text_color=WARNA["teks"],
                anchor="w"
            ).grid(row=1, column=0, sticky="w")

            pill_bg, pill_fg = WARNA_STATUS_KARTU.get(
                jadwal["status"], ("#CBC7D6", WARNA["teks"])
            )
            ctk.CTkLabel(
                baris,
                text=jadwal["status"],
                font=(FONT_SANS, 12, "bold"),
                text_color=pill_fg,
                fg_color=pill_bg,
                corner_radius=12,
                width=96,
                height=26
            ).grid(row=0, column=1, rowspan=2, sticky="e")

    # Menampilkan tugas
    def tampil_tugas(self, data):

        for widget in self.area_tugas.winfo_children():
            widget.destroy()

        if not data:
            ctk.CTkLabel(
                self.area_tugas,
                text="No upcoming tasks.",
                font=(FONT_SANS, 13),
                text_color=WARNA["teks_abu"]
            ).pack(padx=10, pady=12)
            return

        for tugas in data:
            self.buat_kartu_tugas(self.area_tugas, tugas)


    # Menampilkan event
    def tampil_event(self, data):
        for widget in self.area_event.winfo_children():
            widget.destroy()
        if not data:
            ctk.CTkLabel(self.area_event, text="No upcoming events.",
                         font=(FONT_SANS, 13), text_color=WARNA["teks_abu"],
                         height=1).pack(padx=10, pady=8, anchor="n")
        else:
            for event in data:
                self.buat_kartu_event(self.area_event, event)

    # ----------------------------------
    # REFRESH
    # ----------------------------------

    # Posisi scroll horizontal disimpan supaya tidak melompat ke awal
    @staticmethod
    def _posisi_scroll(area):
        try:
            return area._parent_canvas.xview()[0]
        except Exception:
            return 0.0

    @staticmethod
    def _pulihkan_scroll(area, posisi):
        try:
            area.update_idletasks()
            area._parent_canvas.xview_moveto(posisi)
        except Exception:
            pass

    # Mengambil dan menampilkan semua data dan memperbarui tampilan
    def refresh(self):

        data = DashboardData()

        pos_tugas = self._posisi_scroll(self.area_tugas)
        pos_event = self._posisi_scroll(self.area_event)

        self.greeting_label.configure(
            text=data.greeting()
        )

        self.tampil_jadwal(
            data.jadwal_hari_ini()
        )

        # Show the section scrollbar only when today's list actually overflows.
        self.area_jadwal._scrollbar.grid()
        self.area_jadwal.update_idletasks()
        if self.area_jadwal._parent_canvas.yview() == (0.0, 1.0):
            self.area_jadwal._scrollbar.grid_remove()

        self.tampil_tugas(
            data.daftar_tugas()
        )

        self.tampil_event(
            data.daftar_event()
        )

        self._pulihkan_scroll(self.area_tugas, pos_tugas)
        self._pulihkan_scroll(self.area_event, pos_event)

    # Refresh otomatis
    # FR-DB-10
    def refresh_otomatis(self):

        try:
            if not self.halaman.winfo_exists():
                return
        except TclError:
            return

        self.refresh()

        self.id_refresh = self.halaman.after(
            30000,
            self.refresh_otomatis
        )


# ==================================
# MENJALANKAN PROGRAM
# ==================================
