"""Dashboard — Member 5. Active renderer with the final data/priority logic."""
from tkinter import TclError
from datetime import date, datetime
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


        # Halaman utama yang bisa di-scroll
        self.halaman = ctk.CTkScrollableFrame(
            parent,
            fg_color=WARNA["bg"],
            corner_radius=0
        )

        widen_scrollbar(self.halaman)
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
        baris.pack(fill="x", padx=24, pady=(24, 10))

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
        self.header.pack(fill="x", padx=24, pady=(20, 0))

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

        banner = ctk.CTkFrame(self.header, fg_color="#F2C9D1", corner_radius=12)
        banner.pack(fill="x", pady=(14, 0))
        self.greeting_label = ctk.CTkLabel(
            banner,
            text="",
            font=(FONT_SANS, 22, "bold"),
            text_color=WARNA["teks"]
        )
        self.greeting_label.pack(anchor="w", padx=16, pady=(10, 0))

        ctk.CTkLabel(
            banner,
            text="Here's your academic activity at a glance.",
            font=(FONT_SANS, 13),
            text_color="#6B4B57"
        ).pack(anchor="w", padx=16, pady=(0, 12))

        # Today's Schedule
        self.judul(self.halaman, "Today's Schedule")

        self.area_jadwal = ctk.CTkFrame(
            self.halaman,
            fg_color=WARNA["kartu"],
            corner_radius=12,
            border_width=1,
            border_color=WARNA["border"]
        )
        self.area_jadwal.pack(fill="x", padx=24)

        # Upcoming Task
        self.judul(
            self.halaman, "Upcoming Tasks"
        )
        self.area_tugas = self.buat_area_horizontal(160)

        # Upcoming Event
        self.judul(
            self.halaman, "Upcoming Events"
        )
        self.area_event = self.buat_area_horizontal(96)

    # ----------------------------------
    # KARTU TUGAS
    # ----------------------------------

    def buat_kartu_tugas(self, parent, tugas):

        kartu = ctk.CTkFrame(
            parent,
            width=320,
            height=150,
            corner_radius=14,
            border_width=1,
            border_color="#E5DCBB",
            fg_color="#F2ECD3"
        )
        kartu.pack(side="left", padx=(0, 14), pady=6)
        kartu.pack_propagate(True)

        # Baris judul + badge prioritas
        atas = ctk.CTkFrame(kartu, fg_color="transparent")
        atas.pack(fill="x", padx=14, pady=(12, 6))

        ctk.CTkLabel(
            atas,
            text=tugas["title"],
            width=275,
            wraplength=275,
            justify="left",
            font=(FONT_SANS, 15, "bold"),
            text_color=WARNA["teks"],
            anchor="w"
        ).pack(anchor="w")

        prioritas = str(tugas.get("course_priority") or "").strip()
        warna = WARNA_PRIORITAS.get(prioritas.lower())

        if warna:
            ctk.CTkLabel(
                atas,
                text=f"{prioritas.capitalize()} Priority",
                font=(FONT_SANS, 10, "bold"),
                text_color=warna[1],
                fg_color=warna[0],
                corner_radius=10,
                height=20,
                width=90
            ).pack(anchor="w", pady=(3, 0))

        # Detail: mata kuliah, tanggal, jam
        detail = [
            ("📓", tugas.get("course_name") or "No course"),
            ("📅", self.format_tanggal(tugas["deadline_date"])),
            ("⏰", self.format_jam(tugas.get("deadline_time"))),
        ]

        for ikon, teks in detail:

            baris = ctk.CTkFrame(kartu, fg_color="transparent")
            baris.pack(fill="x", padx=14, pady=2)

            ctk.CTkLabel(
                baris,
                text=ikon,
                font=("Segoe UI Emoji", 12),
                width=22,
                text_color=WARNA["teks"]
            ).pack(side="left")

            ctk.CTkLabel(
                baris,
                text=teks,
                font=(FONT_SANS, 13),
                wraplength=250,
                justify="left",
                text_color=WARNA["teks"],
                anchor="w"
            ).pack(side="left", padx=(6, 0))

    # ----------------------------------
    # KARTU EVENT
    # ----------------------------------

    def buat_kartu_event(self, parent, event):
        """Read-only event card: compact date tile, title, location and time."""
        kartu = ctk.CTkFrame(parent, width=322, height=1, corner_radius=14,
                             border_width=1, border_color="#E5B2BD", fg_color="#F2C9D1")
        kartu.pack(side="left", padx=(0, 14), pady=4, anchor="n")
        kartu.pack_propagate(True)
        ctk.CTkFrame(kartu, width=4, height=1, corner_radius=2,
                     fg_color="#B9707F").pack(side="left", fill="y", padx=(8, 0), pady=9)
        date_tile = ctk.CTkFrame(kartu, width=72, height=1, corner_radius=10,
                                fg_color="#FFFFFF", border_width=1, border_color="#E5B2BD")
        date_tile.pack(side="left", padx=(8, 0), pady=8, fill="y")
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
                     font=(FONT_SANS, 12, "bold"), text_color="#7A3F52").pack(padx=2,pady=(5,0))
        ctk.CTkLabel(date_tile, text=day, width=72, height=1,
                     font=(FONT_SANS, 26, "bold"), text_color="#7A3F52").pack(padx=2,pady=(0,5))
        if start and end and end != start:
            suffix = end.strftime("%d %b %Y" if end.year != start.year else "%d %b")
            ctk.CTkLabel(date_tile, text="– "+suffix, width=72, height=1, wraplength=74,
                         font=(FONT_SANS, 10), text_color="#7A3F52").pack(padx=2,pady=(0,5))
        isi = ctk.CTkFrame(kartu, fg_color="transparent")
        isi.pack(side="left", fill="both", expand=True, padx=(10,12), pady=9)
        ctk.CTkLabel(isi, text=event.get("title") or "Event", width=220, height=1,
                     wraplength=220, justify="left", font=(FONT_SANS, 15, "bold"),
                     text_color=WARNA["teks"], anchor="w").pack(anchor="w",pady=(0,3))
        def info_row(icon, value):
            row = ctk.CTkFrame(isi, fg_color="transparent")
            row.pack(anchor="w",fill="x",pady=(0,1))
            ctk.CTkLabel(row,text=icon,width=17,height=1,font=(FONT_SANS,12,"bold"),
                         text_color="#7A3F52").pack(side="left",anchor="n")
            ctk.CTkLabel(row,text=value,wraplength=202,height=1,justify="left",anchor="w",
                         font=(FONT_SANS,12),text_color=WARNA["teks"]).pack(side="left",anchor="n",padx=(3,0))
        info_row("⌖", event.get("location") or "Location TBA")
        t1, t2 = event.get("start_time"), event.get("end_time")
        if t1 or t2:
            info_row("◷", " – ".join(str(t) for t in (t1,t2) if t))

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
                ).pack(fill="x", padx=2)

            teks = (
                f'{jadwal["mulai"]} - {jadwal["selesai"]}'
                f'  |  Room {jadwal["ruang"]}'
                f'  |  {jadwal["sks"]} SKS'
            )

            baris = ctk.CTkFrame(
                self.area_jadwal,
                fg_color="transparent"
            )
            baris.pack(fill="x", padx=16, pady=(10, 10))
            baris.grid_columnconfigure(0, weight=1)

            ctk.CTkLabel(
                baris,
                text=jadwal["nama"],
                wraplength=460,
                justify="left",
                font=(FONT_SANS, 15, "bold"),
                text_color=WARNA["teks"],
                anchor="w"
            ).grid(row=0, column=0, sticky="w")

            ctk.CTkLabel(
                baris,
                text=teks,
                wraplength=460,
                justify="left",
                font=(FONT_SANS, 13),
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
        self.area_tugas.update_idletasks()
        self.area_tugas.configure(height=max(190, max((w.winfo_reqheight() + 16 for w in self.area_tugas.winfo_children()), default=0)))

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
        self.area_event.update_idletasks()
        # Measure natural content (not stretched canvas window) in logical pixels.
        required = max((w.winfo_reqheight() for w in self.area_event.winfo_children()), default=0)
        logical = self.area_event._reverse_widget_scaling(required)
        self.area_event.configure(height=max(94 if data else 68, int(logical + 10)))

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

        self.tampil_tugas(
            data.daftar_tugas()
        )

        self.tampil_event(
            data.daftar_event()
        )

        for area, minimum in ((self.area_tugas, 150),):
            area.update_idletasks()
            area.configure(height=max([minimum] + [w.winfo_reqheight()+12 for w in area.winfo_children()]))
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
