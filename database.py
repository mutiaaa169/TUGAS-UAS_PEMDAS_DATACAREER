import json
import os
import shutil
import tempfile
import time
import tkinter as tk
from tkinter import messagebox

BG = "#EFEFEA"
PANEL = "#C9D0DA"
GREEN = "#3DD68C"
RED = "#E86868"
FONT = ("Arial", 11)
BOLD = ("Arial", 11, "bold")
BIG = ("Georgia", 24)

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datacareer_data.json")

MODES = ["Remote (WFH)", "Hybrid", "On-site"]

MODE_ROWS = [["Remote (WFH)"], ["Hybrid", "On-site"]]
SKILL_ROWS = [["Python", "Microsoft Excel"], ["Statistika", "Power BI"], ["SQL", "Machine Learning"],
              ["Data Visualization", "R"], ["Tableau", "Data Cleaning"]]

PELAMAR_FIELDS = [("Nama Lengkap", "nama"), ("Email", "email"), ("Tanggal lahir", "tgl_lahir"),
                  ("Domisili", "domisili"), ("Pendidikan terakhir", "pendidikan"), ("Keahlian", "keahlian")]
HR_FIELDS = [("Nama Perusahaan", "nama"), ("Industri", "industri"), ("Ukuran Perusahaan", "ukuran"),
             ("Lokasi", "lokasi"), ("Deskripsi Perusahaan", "deskripsi")]

JOB_LEFT = [("Posisi", "posisi"), ("Deskripsi Pekerjaan", "deskripsi"), ("Mode Kerja", "mode"),
            ("Pengalaman Kerja", "pengalaman"), ("Domisili", "domisili")]
JOB_RIGHT = [("Kualifikasi Keahlian (pisahkan dengan koma)", "skills"), ("Umur", "umur"),
             ("Pendidikan Minimum", "pendidikan"), ("Gaji", "gaji"), ("Kuota (jumlah orang)", "kuota")]

STATUS_TEXT = {
    "terkirim": "Lamaran Terkirim",
    "interview": "Undangan Interview - Lihat Detail",
    "tawaran": "Anda Mendapatkan Tawaran (Lihat Detail)",
    "ditolak": "Belum LOLOS/Ditolak",
    "diterima": "Diterima ✓ (Aktif Bekerja)",
    "dibatalkan": "Dibatalkan Otomatis (Sudah Ambil Tawaran Lain)",
}

STATUS_HR = {
    "terkirim": "Pelamar Baru",
    "interview": "Dipanggil Interview",
    "tawaran": "Tawaran Dikirim",
    "ditolak": "Ditolak",
    "diterima": "Diterima",
    "dibatalkan": "Dibatalkan",
}

def center_window(win, w, h):
    
    x = (win.winfo_screenwidth() - w) // 2
    y = (win.winfo_screenheight() - h) // 2
    win.geometry(f"{w}x{h}+{x}+{y}")


def lbl(parent, text, font=FONT, bg=BG, **kw):
    return tk.Label(parent, text=text, font=font, bg=bg, **kw)


def entry(parent, width=30, show=""):
    return tk.Entry(parent, width=width, show=show, font=FONT, relief="solid", bd=2)


def button(parent, text, command, bg="black", fg="white"):
    return tk.Button(parent, text=text, command=command, bg=bg, fg=fg, font=FONT,
                     relief="flat", cursor="hand2", padx=10, pady=3)


def chip(parent, text, bg=PANEL):
    return tk.Label(parent, text=text, bg=bg, font=("Arial", 10), padx=8, pady=2)


def scroll_area(parent, bg=PANEL):
    canvas = tk.Canvas(parent, bg=bg, highlightthickness=0)
    bar = tk.Scrollbar(parent, command=canvas.yview)
    frame = tk.Frame(canvas, bg=bg)
    win = canvas.create_window((0, 0), window=frame, anchor="nw")
    frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.bind("<Configure>", lambda e: canvas.itemconfig(win, width=e.width))
    canvas.configure(yscrollcommand=bar.set)
    bar.pack(side="right", fill="y")
    canvas.pack(side="left", fill="both", expand=True)
    return frame


def filter_buttons(parent, rows, variables, command):
    for row in rows:
        frame = tk.Frame(parent, bg=BG)
        frame.pack(anchor="w", pady=2)
        for name in row:
            variables[name] = tk.IntVar()
            tk.Checkbutton(frame, text=name, variable=variables[name], command=command,
                           indicatoron=0, bg=PANEL, selectcolor=GREEN,
                           relief="flat", font=FONT).pack(side="left", padx=2)

class User:
    """Class induk untuk akun. Pelamar dan HR mewarisi class ini."""
    role = ""        
    fields = []      

    def __init__(self, nama, email, password):
        self.nama = nama
        self.email = email
        self.password = password
        for label, key in self.fields:
            if not hasattr(self, key):
                setattr(self, key, "")

    def to_dict(self):
        data = vars(self).copy()
        data["role"] = self.role
        return data


class Pelamar(User):
    role = "Pelamar"
    fields = PELAMAR_FIELDS


class HR(User):
    role = "HR"
    fields = HR_FIELDS


def make_user(d):
    if d["role"] == "HR":
        user = HR(d["nama"], d["email"], d["password"])
    else:
        user = Pelamar(d["nama"], d["email"], d["password"])
    for key in d:
        if key != "role":
            setattr(user, key, d[key])
    return user


class Job:
    """Satu lowongan kerja."""

    def __init__(self, posisi, perusahaan, hr, deskripsi, mode, pengalaman, domisili,
                 skills, umur, pendidikan, gaji, kuota, terisi=0, aktif=True):
        self.posisi = posisi
        self.perusahaan = perusahaan
        self.hr = hr                  
        self.deskripsi = deskripsi
        self.mode = mode
        self.pengalaman = pengalaman
        self.domisili = domisili
        self.skills = skills          
        self.umur = umur
        self.pendidikan = pendidikan
        self.gaji = gaji
        self.kuota = kuota
        self.terisi = terisi
        self.aktif = aktif

    def skill_list(self):
        return [s.strip() for s in self.skills.split(",") if s.strip() != ""]

    def is_full(self):
        return self.terisi >= self.kuota

    def is_open(self):
        return self.aktif and not self.is_full()

    def badge(self):
        if not self.aktif:
            return "Ditutup", "#AAAAAA"
        if self.is_full():
            return "Kuota Penuh", GREEN
        return "Aktif", "#AAAAAA"

    def to_dict(self):
        return vars(self).copy()


class Application:
    """Satu lamaran: menghubungkan satu pelamar dengan satu lowongan."""

    def __init__(self, job, user, cv, portofolio, status="terkirim", hidden=False,
                 interview=None, tawaran=None):
        self.job = job
        self.user = user
        self.cv = cv
        self.portofolio = portofolio
        self.status = status
        self.hidden = hidden
        self.interview = interview or {}   
        self.tawaran = tawaran or {}       

    def status_text(self):
        return STATUS_TEXT[self.status]

    def status_hr(self):
        return STATUS_HR[self.status]


class Database:
    """Menyimpan semua data dan mengurus penyimpanan ke berkas JSON."""

    def __init__(self, filename):
        self.filename = filename
        self.users = []
        self.jobs = []
        self.applications = []
        if os.path.exists(filename):
            self.load()
        else:
            self.load_starting_data()
            self.save()

    def load_starting_data(self):
        hr = HR("PT. Data Inovasi", "hr@data.com", "123")
        hr.industri = "Teknologi"
        hr.ukuran = "50-100 orang"
        hr.lokasi = "Surabaya"
        hr.deskripsi = "Perusahaan konsultan data"
        self.users = [hr]
        self.jobs = [Job("Junior Data Analyst", "PT. Data Inovasi", "hr@data.com",
                         "Analisis data, visualisasi data, dan pembuatan laporan.",
                         "On-site", "Minimal 1 tahun", "Surabaya",
                         "Python, SQL, Machine Learning, Tableau", "Maksimal 30 tahun",
                         "S1", "Rp 6.000.000 - Rp 8.000.000", 2)]
        self.applications = []

    def to_data(self):
        apps = []
        for a in self.applications:
            apps.append({"job": self.jobs.index(a.job), "user": a.user.email, "cv": a.cv,
                         "portofolio": a.portofolio, "status": a.status, "hidden": a.hidden,
                         "interview": a.interview, "tawaran": a.tawaran})
        return {"users": [u.to_dict() for u in self.users],
                "jobs": [j.to_dict() for j in self.jobs],
                "applications": apps}

    def save(self):
        data = self.to_data()
        folder = os.path.dirname(os.path.abspath(self.filename))
        fd, tmp = tempfile.mkstemp(dir=folder, prefix=".datacareer_", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
                f.flush()
                os.fsync(f.fileno())
            if os.path.exists(self.filename):
                shutil.copy2(self.filename, self.filename + ".bak")   # cadangan versi sebelumnya
            os.replace(tmp, self.filename)
        except Exception:
            if os.path.exists(tmp):
                os.remove(tmp)
            raise

    def load(self):
        try:
            self.read_file(self.filename)
        except (ValueError, KeyError, IndexError, TypeError, OSError):
            broken = self.filename + ".rusak-" + time.strftime("%Y%m%d-%H%M%S")
            try:
                shutil.copy2(self.filename, broken)
            except OSError:
                pass
            try:
                self.read_file(self.filename + ".bak")
                messagebox.showwarning("Peringatan", "File data rusak, data dipulihkan dari cadangan terakhir.")
            except (ValueError, KeyError, IndexError, TypeError, OSError):
                messagebox.showwarning("Peringatan", "File data rusak, aplikasi memakai data awal.\n"
                                       "Salinan file rusak disimpan sebagai:\n" + broken)
                self.load_starting_data()

    def read_file(self, filename):
        with open(filename, "r", encoding="utf-8") as f:
            data = json.load(f)
        users = [make_user(d) for d in data["users"]]
        jobs = [Job(**d) for d in data["jobs"]]
        self.users, self.jobs, self.applications = users, jobs, []
        for a in data["applications"]:
            user = self.find_user(a["user"])
            if user is not None:
                self.applications.append(Application(self.jobs[a["job"]], user, a["cv"],
                                                     a["portofolio"], a["status"], a["hidden"],
                                                     a.get("interview"), a.get("tawaran")))

    def find_user(self, email):
        for u in self.users:
            if u.email == email:
                return u
        return None

    def login(self, username, password):
        for u in self.users:
            if (u.email == username or u.nama == username) and u.password == password:
                return u
        return None

    def jobs_of(self, hr):
        return [j for j in self.jobs if j.hr == hr.email]

    def apps_of(self, user):
        return [a for a in self.applications if a.user is user]

    def apps_for_hr(self, hr, job=None):
        result = []
        for a in self.applications:
            if a.job.hr != hr.email or a.hidden:
                continue
            if job is not None and a.job is not job:
                continue
            result.append(a)
        return result

    def count_applicants(self, job):
        total = 0
        for a in self.applications:
            if a.job is job:
                total += 1
        return total

    def already_applied(self, job, user):
        for a in self.applications:
            if a.job is job and a.user is user:
                return True
        return False

    def accept_offer(self, app):
        app.status = "diterima"
        app.job.terisi += 1
        for other in self.applications:
            if other.user is app.user and other is not app and other.status != "ditolak":
                other.status = "dibatalkan"
