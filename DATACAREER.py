import json
import os
import tkinter as tk
from tkinter import messagebox, filedialog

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
    # menaruh jendela di tengah layar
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
    # frame yang bisa digulir ke atas dan ke bawah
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
    # membuat tombol filter, baris demi baris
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
    role = ""        # diisi oleh class anak
    fields = []      # kolom profil, diisi oleh class anak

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

    def save(self):
        apps = []
        for a in self.applications:
            apps.append({"job": self.jobs.index(a.job), "user": a.user.email, "cv": a.cv,
                         "portofolio": a.portofolio, "status": a.status, "hidden": a.hidden,
                         "interview": a.interview, "tawaran": a.tawaran})
        data = {"users": [u.to_dict() for u in self.users],
                "jobs": [j.to_dict() for j in self.jobs],
                "applications": apps}
        with open(self.filename, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    def load(self):
        try:
            with open(self.filename, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.users = [make_user(d) for d in data["users"]]
            self.jobs = [Job(**d) for d in data["jobs"]]
            self.applications = []
            for a in data["applications"]:
                user = self.find_user(a["user"])
                if user is not None:
                    self.applications.append(Application(self.jobs[a["job"]], user, a["cv"],
                                                         a["portofolio"], a["status"], a["hidden"],
                                                         a.get("interview"), a.get("tawaran")))
        except (ValueError, KeyError, IndexError, TypeError):
            messagebox.showwarning("Peringatan", "File data rusak, aplikasi memakai data awal.")
            self.load_starting_data()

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


class AuthPages:
    def login_page(self):
        self.clear()
        box = self.center_box()
        lbl(box, "DataCareer", ("Georgia", 48)).pack(pady=(0, 5))
        lbl(box, "Let's start a career", ("Arial", 14)).pack(pady=10)
        lbl(box, "Username (email atau nama)").pack()
        e_user = entry(box, 35)
        e_user.pack(pady=5, ipady=6)
        lbl(box, "Password").pack()
        e_pass = entry(box, 35, "*")
        e_pass.pack(pady=5, ipady=6)
        tk.Button(box, text="Forgot Password?", command=self.reset_page, bg=BG, fg="grey",
                  relief="flat", cursor="hand2").pack()

        def do_login():
            user = self.db.login(e_user.get(), e_pass.get())
            if user is None:
                messagebox.showerror("Gagal", "Username atau password salah!")
            else:
                self.current_user = user
                self.open_home()

        button(box, "Login", do_login, bg="#8A7468").pack(pady=15)
        tk.Button(box, text="Sign up", command=self.signup_page, bg=BG, relief="flat",
                  font=FONT, cursor="hand2").pack()

    def reset_page(self):
        self.clear()
        button(self.root, "← Back", self.login_page, bg=BG, fg="black").place(x=20, y=20)
        box = self.center_box()
        lbl(box, "RESET PASSWORD", ("Arial", 20, "bold")).pack(pady=(0, 20))
        lbl(box, "New Password").pack(anchor="w")
        e_new = entry(box, 40, "*")
        e_new.pack(pady=(0, 10), ipady=5)
        lbl(box, "Confirm New Password").pack(anchor="w")
        e_confirm = entry(box, 40, "*")
        e_confirm.pack(pady=(0, 10), ipady=5)
        lbl(box, "Email").pack(anchor="w")
        e_email = entry(box, 40)
        e_email.pack(pady=(0, 10), ipady=5)

        def do_reset():
            if e_new.get() == "" or e_confirm.get() == "" or e_email.get() == "":
                messagebox.showwarning("Peringatan", "Semua kolom harus diisi!")
                return
            if e_new.get() != e_confirm.get():
                messagebox.showwarning("Peringatan", "Password baru dan konfirmasi tidak sama!")
                return
            user = self.db.find_user(e_email.get())
            if user is None:
                messagebox.showerror("Gagal", "Email tidak terdaftar!")
                return
            user.password = e_new.get()      
            self.db.save()                   
            messagebox.showinfo("Berhasil", "Password berhasil diubah. Silakan login.")
            self.login_page()

        button(box, "Reset Password", do_reset).pack(pady=20)

    def signup_page(self):
        self.clear()
        box = self.center_box()
        lbl(box, "DataCareer", ("Georgia", 48)).pack()
        lbl(box, "Sign up", ("Arial", 14)).pack()
        form = tk.Frame(box, bg=BG)
        form.pack(pady=15)

        role = tk.StringVar(value="Pelamar")
        lbl(form, "Daftar sebagai").grid(row=0, column=0, sticky="w", padx=20)
        tk.Radiobutton(form, text="Pelamar", variable=role, value="Pelamar", bg=BG,
                       font=FONT).grid(row=1, column=0, sticky="w", padx=20)
        tk.Radiobutton(form, text="HR Perusahaan", variable=role, value="HR", bg=BG,
                       font=FONT).grid(row=2, column=0, sticky="w", padx=20)
        lbl(form, "Nama lengkap atau nama perusahaan").grid(row=3, column=0, sticky="w", padx=20, pady=(15, 0))
        e_nama = entry(form, 40)
        e_nama.grid(row=4, column=0, padx=20, ipady=5)

        lbl(form, "Email").grid(row=0, column=1, sticky="w", padx=20)
        e_email = entry(form, 40)
        e_email.grid(row=1, column=1, padx=20, ipady=5)
        lbl(form, "Kata Sandi").grid(row=3, column=1, sticky="w", padx=20, pady=(15, 0))
        e_pass = entry(form, 40, "*")
        e_pass.grid(row=4, column=1, padx=20, ipady=5)

        def do_signup():
            if e_nama.get() == "" or e_email.get() == "" or e_pass.get() == "":
                messagebox.showwarning("Peringatan", "Semua kolom harus diisi!")
                return
            if "@" not in e_email.get():
                messagebox.showwarning("Peringatan", "Format email tidak benar!")
                return
            if self.db.find_user(e_email.get()) is not None:
                messagebox.showerror("Gagal", "Email sudah terdaftar!")
                return
            if role.get() == "HR":
                user = HR(e_nama.get(), e_email.get(), e_pass.get())
            else:
                user = Pelamar(e_nama.get(), e_email.get(), e_pass.get())
            self.db.users.append(user)
            self.db.save()
            messagebox.showinfo("Berhasil", "Akun dibuat! Silakan lengkapi profil Anda.")
            self.profile_form(user, self.login_page)

        button(box, "Daftar", do_signup).pack(pady=10)
        button(box, "← Kembali ke Login", self.login_page, bg=BG, fg="black").pack()

    
    def profile_form(self, user, next_page):
        self.clear()
        box = self.center_box()
        if user.role == "Pelamar":
            lbl(box, "Profil saya", BIG).pack(pady=15)
        else:
            lbl(box, "Profil\nPerusahaan", ("Georgia", 32), justify="center").pack(pady=15)

        form = tk.Frame(box, bg=BG)
        form.pack(pady=5)
        entries = {}
        for i, (text, key) in enumerate(user.fields):
            lbl(form, text).grid(row=i, column=0, sticky="w", padx=30, pady=8)
            e = entry(form, 50)
            e.grid(row=i, column=1, padx=30, pady=8, ipady=4)
            e.insert(0, getattr(user, key))
            if key == "email":
                e.config(state="readonly")   
            entries[key] = e

        def save():
            if entries["nama"].get() == "":
                messagebox.showwarning("Peringatan", "Nama tidak boleh kosong!")
                return
            for key in entries:
                setattr(user, key, entries[key].get())
            if user.role == "HR":
                for job in self.db.jobs_of(user):
                    job.perusahaan = user.nama
            self.db.save()
            messagebox.showinfo("Berhasil", "Profil berhasil disimpan!")
            next_page()

        button(box, "Simpan Profil", save).pack(pady=10)
        if next_page == self.profile_page:
            button(box, "Batal", self.profile_page, bg=BG, fg="black").pack()

    def profile_page(self):
        self.clear()
        self.navbar("profil")
        panel = tk.Frame(self.root, bg=PANEL)
        panel.pack(fill="both", expand=True, padx=40, pady=10)
        inner = tk.Frame(panel, bg=PANEL)
        inner.place(relx=0.5, rely=0.5, anchor="center")
        user = self.current_user
        for i, (text, key) in enumerate(user.fields):
            lbl(inner, text + " :", BOLD, PANEL).grid(row=i, column=0, sticky="w", padx=30, pady=10)
            lbl(inner, getattr(user, key) or "-", FONT, PANEL).grid(row=i, column=1, sticky="w", padx=30)
        row = len(user.fields)
        button(inner, "Edit Profil", lambda: self.profile_form(user, self.profile_page)).grid(
            row=row, column=0, padx=30, pady=20, sticky="w")
        button(inner, "Keluar", self.logout, bg=RED, fg="black").grid(row=row, column=1, padx=30, sticky="w")


class PelamarPages:
    def job_search_page(self):
        self.clear()
        self.navbar("Cari Loker")
        mode_vars = {}
        skill_vars = {}

        def show_jobs():
            for w in list_frame.winfo_children():
                w.destroy()
            picked_modes = [m for m in mode_vars if mode_vars[m].get() == 1]
            picked_skills = [s.lower() for s in skill_vars if skill_vars[s].get() == 1]
            found = 0
            for job in self.db.jobs:
                if not job.is_open():
                    continue
                if len(picked_modes) > 0 and job.mode not in picked_modes:
                    continue
                job_skills = [s.lower() for s in job.skill_list()]
                if len(picked_skills) > 0 and not any(s in job_skills for s in picked_skills):
                    continue
                if e_dom.get().lower() not in job.domisili.lower():
                    continue
                found += 1
                card = tk.Frame(list_frame, bg="white")
                card.pack(fill="x", padx=15, pady=8)
                card.columnconfigure(0, weight=1)
                lbl(card, job.posisi, BOLD, "white").grid(row=0, column=0, sticky="w", padx=15, pady=(10, 0))
                lbl(card, job.perusahaan, FONT, "white").grid(row=1, column=0, sticky="w", padx=15)
                row1 = tk.Frame(card, bg="white")
                row1.grid(row=2, column=0, sticky="w", padx=15, pady=5)
                chip(row1, job.mode, GREEN).pack(side="left", padx=3)
                chip(row1, job.domisili).pack(side="left", padx=3)
                row2 = tk.Frame(card, bg="white")
                row2.grid(row=3, column=0, sticky="w", padx=15, pady=(0, 10))
                for s in job.skill_list():
                    chip(row2, s).pack(side="left", padx=3)
                button(card, "Lihat Detail & Lamar", lambda j=job: self.detail_window(j),
                       bg=RED, fg="black").grid(row=0, column=1, rowspan=4, padx=15)
            if found == 0:
                lbl(list_frame, "Tidak ada lowongan yang cocok.", FONT, PANEL).pack(pady=30)

        left = tk.Frame(self.root, bg=BG)
        left.pack(side="left", fill="y", padx=20, anchor="n")
        lbl(left, "Filter loker", ("Arial", 12, "bold")).pack(anchor="w", pady=5)
        lbl(left, "Mode Kerja").pack(anchor="w", pady=(10, 2))
        filter_buttons(left, MODE_ROWS, mode_vars, show_jobs)
        lbl(left, "Keahlian Data").pack(anchor="w", pady=(15, 2))
        filter_buttons(left, SKILL_ROWS, skill_vars, show_jobs)
        lbl(left, "Domisili").pack(anchor="w", pady=(15, 2))
        e_dom = entry(left, 22)
        e_dom.pack(anchor="w", ipady=3)
        e_dom.bind("<KeyRelease>", lambda event: show_jobs())

        right = tk.Frame(self.root, bg=PANEL)
        right.pack(side="right", fill="both", expand=True, padx=20, pady=10)
        lbl(right, "Rekomendasi Pekerjaan Anda", ("Arial", 14, "bold"), PANEL).pack(anchor="w", padx=15, pady=10)
        list_frame = scroll_area(right)

        show_jobs()

    def detail_window(self, job):
        win = tk.Toplevel(self.root)
        win.title("Detail Lowongan")
        center_window(win, 900, 560)
        win.configure(bg=BG)

        head = tk.Frame(win, bg=BG)
        head.pack(fill="x", padx=20, pady=10)
        head_left = tk.Frame(head, bg=BG)
        head_left.pack(side="left")
        lbl(head_left, job.posisi, BIG).pack(anchor="w")
        lbl(head_left, job.perusahaan).pack(anchor="w")
        chip(head_left, job.mode, GREEN).pack(anchor="w", pady=3)
        button(head, "Tutup", win.destroy, bg=BG, fg="black").pack(side="right", anchor="n")

        body = tk.Frame(win, bg=BG, highlightbackground="black", highlightthickness=2)
        body.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        info = tk.Frame(body, bg=BG)
        info.pack(side="left", fill="both", expand=True, padx=15, pady=10)
        form = tk.Frame(body, bg=BG)
        form.pack(side="right", fill="both", expand=True, padx=15, pady=10)


        lbl(info, "Deskripsi Pekerjaan", BOLD).pack(anchor="w")
        lbl(info, job.deskripsi, wraplength=380, justify="left").pack(anchor="w", pady=5)
        lbl(info, "Kualifikasi", BOLD).pack(anchor="w", pady=(10, 0))
        lbl(info, "• Pengalaman: " + job.pengalaman + "\n• Pendidikan minimum: " + job.pendidikan +
            "\n• Umur: " + job.umur, justify="left").pack(anchor="w", pady=5)
        lbl(info, "Gaji: " + job.gaji, BOLD).pack(anchor="w", pady=(10, 0))
        lbl(info, "Kuota: " + str(job.kuota - job.terisi) + " Orang dibutuhkan", BOLD).pack(anchor="w")
        lbl(info, "Keahlian", BOLD).pack(anchor="w", pady=(10, 3))
        skills_row = tk.Frame(info, bg=BG)
        skills_row.pack(anchor="w")
        for s in job.skill_list():
            chip(skills_row, s).pack(side="left", padx=3)

        lbl(form, "Kirim Lamaran Anda", ("Arial", 13, "bold")).pack(anchor="w")
        lbl(form, "Nama Lengkap").pack(anchor="w")
        e_nama = entry(form, 40)
        e_nama.pack(anchor="w", ipady=4, pady=3)
        e_nama.insert(0, self.current_user.nama)
        lbl(form, "Email").pack(anchor="w")
        e_email = entry(form, 40)
        e_email.pack(anchor="w", ipady=4, pady=3)
        e_email.insert(0, self.current_user.email)

        cv_path = tk.StringVar()
        cv_box = tk.Frame(form, bg=PANEL)
        cv_box.pack(fill="x", pady=8)
        lbl(cv_box, "Unggah CV (PDF)", FONT, PANEL).pack(anchor="w", padx=10, pady=(8, 0))
        cv_label = lbl(cv_box, "Belum ada file", FONT, PANEL)

        def pick_cv():
            path = filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")], parent=win)
            if path:
                cv_path.set(path)
                cv_label.config(text=path.split("/")[-1])

        button(cv_box, "Pilih File", pick_cv, bg="#8092A5", fg="black").pack(anchor="w", padx=10, pady=5)
        cv_label.pack(anchor="w", padx=10, pady=(0, 8))

        lbl(form, "Tautan Portfolio (Opsional)").pack(anchor="w")
        e_port = entry(form, 40)
        e_port.pack(anchor="w", ipady=4, pady=3)

        def send():
            if e_nama.get() == "" or e_email.get() == "" or cv_path.get() == "":
                messagebox.showwarning("Peringatan", "Nama, email, dan CV wajib diisi!", parent=win)
                return
            if self.db.already_applied(job, self.current_user):
                messagebox.showinfo("Info", "Anda sudah melamar di lowongan ini.", parent=win)
                return
            # membuat objek Application baru
            app = Application(job, self.current_user, cv_path.get(), e_port.get())
            self.db.applications.append(app)
            self.db.save()
            messagebox.showinfo("Berhasil", "Lamaran berhasil dikirim!", parent=win)
            win.destroy()

        button(form, "Kirim Lamaran Sekarang", send, bg=RED, fg="black").pack(anchor="e", pady=10)

    
    def tracker_page(self):
        self.clear()
        self.navbar("Tracker Lamaran")
        panel = tk.Frame(self.root, bg=PANEL)
        panel.pack(fill="both", expand=True, padx=40, pady=10)
        lbl(panel, "NB : Status diperbarui oleh HR perusahaan.", FONT, PANEL).pack(side="bottom", anchor="w", padx=20, pady=8)
        table = scroll_area(panel)
        for i in range(3):
            table.columnconfigure(i, weight=1, uniform="col")
        for i, text in enumerate(["Posisi", "Perusahaan", "Status"]):
            lbl(table, text, ("Arial", 14), PANEL).grid(row=0, column=i, pady=10)

        r = 1
        for app in self.db.apps_of(self.current_user):
            tk.Frame(table, height=2, bg="black").grid(row=r, column=0, columnspan=3, sticky="ew", padx=20)
            lbl(table, app.job.posisi, FONT, PANEL).grid(row=r + 1, column=0, pady=10)
            lbl(table, app.job.perusahaan, FONT, PANEL).grid(row=r + 1, column=1)
            box = tk.Frame(table, bg=PANEL)
            box.grid(row=r + 1, column=2, pady=10)
            if app.status == "diterima":
                lbl(box, app.status_text(), ("Arial", 12, "bold"), PANEL, fg="green").pack()
            elif app.status == "tawaran" or app.status == "dibatalkan":
                lbl(box, app.status_text(), ("Arial", 9), PANEL, wraplength=200).pack()
            else:
                lbl(box, app.status_text(), FONT, "white", wraplength=200, padx=10, pady=3).pack()
            if app.status == "interview" and app.interview:
                button(box, "Lihat Undangan", lambda a=app: self.interview_window(a), bg="white", fg="black").pack(pady=2)
            if app.status == "diterima" and app.tawaran:
                button(box, "Lihat Ucapan Selamat", lambda a=app: self.offer_window(a), bg="white", fg="black").pack(pady=2)
            if app.status == "ditolak" and not app.tawaran:   # ditolak oleh HR
                lbl(box, "Terima kasih sudah mendaftar.\nTetap semangat, jangan menyerah!",
                    FONT, PANEL, wraplength=250).pack(pady=2)
            if app.status == "tawaran":
                if app.tawaran:
                    button(box, "Lihat Detail Tawaran", lambda a=app: self.offer_window(a), bg="white", fg="black").pack(pady=2)
                button(box, "Ambil Tawaran", lambda a=app: self.take_offer(a), bg="white", fg="black").pack(pady=2)
                button(box, "Tolak", lambda a=app: self.reject_offer(a), bg="white", fg="black").pack(pady=2)
            r += 2
        if r == 1:
            lbl(table, "Belum ada lamaran.", FONT, PANEL).grid(row=1, column=0, columnspan=3, pady=30)

    def take_offer(self, app):
        ok = messagebox.askyesno("Ambil Tawaran Kerja ?",
                                 "Apakah Anda yakin ingin mengambil tawaran posisi " + app.job.posisi +
                                 " di " + app.job.perusahaan +
                                 "? Semua lamaran & tawaran Anda di perusahaan lain akan otomatis dibatalkan.")
        if ok:
            self.db.accept_offer(app)
            self.db.save()
            self.tracker_page()
            self.offer_window(app)   

    def reject_offer(self, app):
        ok = messagebox.askyesno("Tolak Tawaran Kerja ?",
                                 "Apakah Anda yakin ingin menolak tawaran dari " + app.job.perusahaan +
                                 "? Lamaran Anda di perusahaan lain akan tetap berjalan normal.")
        if ok:
            app.status = "ditolak"
            self.db.save()
            self.tracker_page()

   
    def interview_window(self, app):
        self.detail_message("Undangan Interview",
                            app.job.posisi + " - " + app.job.perusahaan, app.interview)

    def offer_window(self, app):
        if app.status == "diterima":
            title = "🎉 Selamat! Anda Resmi Diterima"
        else:
            title = "Tawaran Kerja"
        self.detail_message(title, app.job.posisi + " - " + app.job.perusahaan, app.tawaran)

    def detail_message(self, title, subtitle, data):
        if not data:
            return
        win = tk.Toplevel(self.root)
        win.title(title)
        center_window(win, 550, 420)
        win.configure(bg=BG)
        lbl(win, title, ("Georgia", 18)).pack(pady=(15, 2))
        lbl(win, subtitle, BOLD).pack(pady=(0, 10))
        info = tk.Frame(win, bg=PANEL, padx=20, pady=15)
        info.pack(fill="x", padx=25, pady=5)
        for i, key in enumerate(data):
            lbl(info, key + " :", BOLD, PANEL).grid(row=i, column=0, sticky="nw", pady=3)
            lbl(info, data[key], FONT, PANEL, wraplength=250, justify="left").grid(row=i, column=1, sticky="w", padx=10)
        button(win, "Tutup", win.destroy).pack(pady=15)


class HRPages:
    def my_jobs_page(self):
        self.clear()
        self.navbar("Publikasi Lowongan")
        button(self.root, "⊕ Pasang Loker Baru", lambda: self.job_form(None), bg=PANEL, fg="black").pack(anchor="e", padx=40)
        tk.Frame(self.root, height=2, bg="black").pack(fill="x", pady=5)
        area = scroll_area(self.root, BG)
        area.columnconfigure(0, weight=1, uniform="col")
        area.columnconfigure(1, weight=1, uniform="col")

        i = 0
        for job in self.db.jobs_of(self.current_user):
            card = tk.Frame(area, bg="white", padx=15, pady=10)
            card.grid(row=i // 2, column=i % 2, padx=15, pady=10, sticky="nsew")
            card.columnconfigure(0, weight=1)
            i += 1
            badge, color = job.badge()
            total = self.db.count_applicants(job)

            lbl(card, job.posisi, ("Arial", 13, "bold"), "white").grid(row=0, column=0, sticky="w")
            chip(card, badge, color).grid(row=0, column=1, sticky="e")
            lbl(card, job.mode + "  •  " + job.domisili, FONT, "white").grid(row=1, column=0, sticky="w")
            lbl(card, "Kuota: " + str(job.terisi) + " / " + str(job.kuota) + " Terisi",
                FONT, "white").grid(row=2, column=0, sticky="w", pady=10)
            bottom = tk.Frame(card, bg="white")
            bottom.grid(row=3, column=0, columnspan=2, sticky="ew")
            lbl(bottom, str(total) + " Pelamar Masuk", FONT, "white").pack(side="left")
            if job.aktif:
                button(bottom, "Tutup", lambda j=job: self.toggle_job(j), bg="white", fg="black").pack(side="right")
            else:
                button(bottom, "Buka", lambda j=job: self.toggle_job(j), bg="white", fg="black").pack(side="right")
            button(bottom, "Edit", lambda j=job: self.job_form(j), bg="white", fg="black").pack(side="right")
            button(bottom, "Lihat Pelamar", lambda j=job: self.applicants_page(j), bg="white", fg="black").pack(side="right")
        if i == 0:
            lbl(area, "Belum ada lowongan. Klik 'Pasang Loker Baru'.", FONT, BG).grid(row=0, column=0, columnspan=2, pady=30)

    def toggle_job(self, job):
        job.aktif = not job.aktif
        self.db.save()
        self.my_jobs_page()

    def job_form(self, job):
        self.clear()
        self.navbar("Publikasi Lowongan")
        if job is None:
            lbl(self.root, "Pasang Lowongan Baru", BIG).pack(pady=10)
        else:
            lbl(self.root, "Edit Lowongan", BIG).pack(pady=10)

        form = tk.Frame(self.root, bg=BG)
        form.pack(pady=5)
        entries = {}

        for i, (text, key) in enumerate(JOB_LEFT):
            lbl(form, text).grid(row=i * 2, column=0, sticky="w", padx=30, pady=(5, 0))
            if key == "mode":
                mode_var = tk.StringVar(value=getattr(job, key) if job else MODES[0])
                om = tk.OptionMenu(form, mode_var, *MODES)
                om.config(font=FONT, bg="white", width=34)
                om.grid(row=i * 2 + 1, column=0, sticky="w", padx=30, pady=(2, 5))
                entries[key] = mode_var
            else:
                e = entry(form, 40)
                e.grid(row=i * 2 + 1, column=0, padx=30, pady=(2, 5), ipady=4)
                if job:
                    e.insert(0, str(getattr(job, key)))
                entries[key] = e

        for i, (text, key) in enumerate(JOB_RIGHT):
            lbl(form, text).grid(row=i * 2, column=1, sticky="w", padx=30, pady=(5, 0))
            if key == "skills":
                entries[key] = self.skill_picker(form, i * 2 + 1, job)
                continue
            e = entry(form, 40)
            e.grid(row=i * 2 + 1, column=1, padx=30, pady=(2, 5), ipady=4)
            if job:
                e.insert(0, str(getattr(job, key)))
            entries[key] = e

        def save():
            for key in entries:
                if entries[key].get().strip() == "":
                    messagebox.showwarning("Peringatan", "Semua kolom wajib diisi!")
                    return
            if not entries["kuota"].get().strip().isdigit() or int(entries["kuota"].get().strip()) <= 0:
                messagebox.showwarning("Peringatan", "Kuota harus berupa angka lebih dari 0!")
                return

            kuota_baru = int(entries["kuota"].get().strip())
            if job is None:
                loker = Job(
                    entries["posisi"].get(), self.current_user.nama, self.current_user.email,
                    entries["deskripsi"].get(), entries["mode"].get(), entries["pengalaman"].get(),
                    entries["domisili"].get(), entries["skills"].get(), entries["umur"].get(),
                    entries["pendidikan"].get(), entries["gaji"].get(), kuota_baru
                )
                self.db.jobs.append(loker)
            else:
                if kuota_baru < job.terisi:
                    messagebox.showwarning("Peringatan", "Kuota tidak boleh kurang dari jumlah terisi!")
                    return
                for key in entries:
                    if key != "kuota":
                        setattr(job, key, entries[key].get())
                job.kuota = kuota_baru

            self.db.save()
            messagebox.showinfo("Berhasil", "Lowongan berhasil disimpan!")
            self.my_jobs_page()

        btn_box = tk.Frame(self.root, bg=BG)
        btn_box.pack(pady=15)
        button(btn_box, "Simpan Lowongan", save, bg=GREEN, fg="black").pack(side="left", padx=10)
        button(btn_box, "Batal", self.my_jobs_page, bg=RED, fg="black").pack(side="left", padx=10)

    def skill_picker(self, form, row, job):
        box = tk.Frame(form, bg=BG)
        box.grid(row=row, column=1, sticky="w", padx=30, pady=(2, 5))
        checks = tk.Frame(box, bg=BG)
        checks.pack(anchor="w")
        result = tk.StringVar()   
        variables = {}

        def update():
            result.set(", ".join(s for s in variables if variables[s].get() == 1))

        def add_check(name, checked):
            n = len(variables)
            variables[name] = tk.IntVar(value=checked)
            tk.Checkbutton(checks, text=name, variable=variables[name], command=update,
                           bg=BG, font=("Arial", 10)).grid(row=n // 3, column=n % 3, sticky="w")

        chosen = job.skill_list() if job else []
        for skill_row in SKILL_ROWS:
            for name in skill_row:
                add_check(name, 1 if name.lower() in [s.lower() for s in chosen] else 0)
        for name in chosen:
            if name.lower() not in [s.lower() for s in variables]:
                add_check(name, 1)

        add_box = tk.Frame(box, bg=BG)
        add_box.pack(anchor="w", pady=(3, 0))
        lbl(add_box, "+ Tambah Keahlian Baru", ("Arial", 10)).pack(side="left")
        e_new = entry(add_box, 15)
        e_new.pack(side="left", padx=5)

        def add_skill():
            name = e_new.get().replace(",", " ").strip()
            if name == "":
                return
            for s in variables:
                if s.lower() == name.lower():   
                    variables[s].set(1)
                    break
            else:
                add_check(name, 1)
            e_new.delete(0, "end")
            update()

        button(add_box, "Tambah", add_skill, bg=PANEL, fg="black").pack(side="left")
        update()
        return result

    def message_form(self, parent, title, fields, on_send):
        # jendela isian untuk undangan interview dan tawaran kerja
        win = tk.Toplevel(parent)
        win.title(title)
        center_window(win, 550, 480)
        win.configure(bg=BG)
        lbl(win, title, ("Arial", 14, "bold")).pack(pady=10)
        entries = {}
        for text, default in fields:
            lbl(win, text).pack(anchor="w", padx=30)
            e = entry(win, 60)
            e.pack(padx=30, pady=(2, 8), ipady=3)
            e.insert(0, default)
            entries[text] = e

        def send():
            data = {text: entries[text].get().strip() for text in entries}
            if "" in data.values():
                messagebox.showwarning("Peringatan", "Semua kolom wajib diisi!", parent=win)
                return
            win.destroy()
            on_send(data)

        btn_box = tk.Frame(win, bg=BG)
        btn_box.pack(pady=10)
        button(btn_box, "Kirim", send, bg=GREEN, fg="black").pack(side="left", padx=5)
        button(btn_box, "Batal", win.destroy, bg=RED, fg="black").pack(side="left", padx=5)
        win.grab_set()

    # ----- HR: daftar & proses pelamar -----
    def applicants_page(self, filter_job=None):
        self.clear()
        self.navbar("Pelamar")
        top = tk.Frame(self.root, bg=BG)
        top.pack(fill="x", padx=40, pady=5)
        if filter_job is None:
            lbl(top, "Semua Pelamar Masuk", ("Arial", 14, "bold")).pack(side="left")
        else:
            lbl(top, "Pelamar: " + filter_job.posisi, ("Arial", 14, "bold")).pack(side="left")
            button(top, "Tampilkan Semua", lambda: self.applicants_page(None), bg=PANEL, fg="black").pack(side="right")

        panel = tk.Frame(self.root, bg=PANEL)
        panel.pack(fill="both", expand=True, padx=40, pady=10)
        table = scroll_area(panel)
        for i in range(4):
            table.columnconfigure(i, weight=1, uniform="col")
        for i, text in enumerate(["Nama Pelamar", "Posisi", "Status", "Aksi"]):
            lbl(table, text, BOLD, PANEL).grid(row=0, column=i, pady=10)

        r = 1
        for app in self.db.apps_for_hr(self.current_user, filter_job):
            tk.Frame(table, height=2, bg="black").grid(row=r, column=0, columnspan=4, sticky="ew", padx=20)
            lbl(table, app.user.nama, FONT, PANEL).grid(row=r + 1, column=0, pady=10)
            lbl(table, app.job.posisi, FONT, PANEL).grid(row=r + 1, column=1)
            lbl(table, app.status_hr(), BOLD, PANEL).grid(row=r + 1, column=2)
            button(table, "Detail & Proses", lambda a=app: self.applicant_detail_window(a, filter_job),
                   bg="black", fg="white").grid(row=r + 1, column=3)
            r += 2
        if r == 1:
            lbl(table, "Belum ada pelamar masuk.", FONT, PANEL).grid(row=1, column=0, columnspan=4, pady=30)

    def applicant_detail_window(self, app, filter_job):
        win = tk.Toplevel(self.root)
        win.title("Detail Pelamar")
        center_window(win, 550, 470)
        win.configure(bg=BG)

        lbl(win, app.user.nama, BIG).pack(pady=(15, 2))
        lbl(win, "Melamar: " + app.job.posisi, BOLD).pack(pady=(0, 10))

        info = tk.Frame(win, bg=PANEL, padx=20, pady=15)
        info.pack(fill="x", padx=25, pady=5)

        data_pelamar = [
            ("Email", app.user.email),
            ("Domisili", getattr(app.user, "domisili", "-") or "-"),
            ("Pendidikan", getattr(app.user, "pendidikan", "-") or "-"),
            ("Keahlian", getattr(app.user, "keahlian", "-") or "-"),
            ("File CV", app.cv.split("/")[-1] if app.cv else "-"),
            ("Portofolio", app.portofolio or "-"),
            ("Status", app.status_hr())
        ]
        for i, (k, v) in enumerate(data_pelamar):
            lbl(info, k + " :", BOLD, PANEL).grid(row=i, column=0, sticky="w", pady=3)
            lbl(info, v, FONT, PANEL, wraplength=300, justify="left").grid(row=i, column=1, sticky="w", padx=10)

        def ubah_status(status_baru):
            if status_baru == "tawaran" and app.job.is_full():
                messagebox.showwarning("Kuota Penuh", "Kuota lowongan ini sudah penuh!", parent=win)
                return
            app.status = status_baru
            self.db.save()
            win.destroy()
            self.applicants_page(filter_job)

        def undang_interview():
            def kirim(data):
                app.interview = data
                ubah_status("interview")

            self.message_form(win, "Undangan Interview", [
                ("Tanggal & Waktu", ""),
                ("Metode / Lokasi", ""),
                ("Tautan Meeting / Ruangan", ""),
                ("Catatan Tambahan", "Siapkan ringkasan proyek portofolio Anda."),
            ], kirim)

        def kirim_tawaran():
            if app.job.is_full():
                messagebox.showwarning("Kuota Penuh", "Kuota lowongan ini sudah penuh!", parent=win)
                return

            def kirim(data):
                app.tawaran = data
                ubah_status("tawaran")

            self.message_form(win, "Tawaran Kerja", [
                ("Posisi & Gaji", app.job.posisi + " | " + app.job.gaji),
                ("Tanggal Mulai Bekerja", ""),
                ("Lokasi Kantor", self.current_user.lokasi),
                ("Dokumen yang Harus Dibawa", "KTP, Ijazah, NPWP, Pas Foto"),
                ("Pesan Selamat", "Selamat bergabung di tim kami!"),
            ], kirim)

        def sembunyikan():
            ok = messagebox.askyesno("Hapus", "Hapus lamaran ini dari daftar pelamar?", parent=win)
            if ok:
                app.hidden = True
                self.db.save()
                win.destroy()
                self.applicants_page(filter_job)

        btn_box = tk.Frame(win, bg=BG)
        btn_box.pack(pady=15)
        if app.status == "terkirim" or app.status == "interview":
            if app.status == "terkirim":
                button(btn_box, "Panggil Interview", undang_interview, bg="#8092A5", fg="black").pack(side="left", padx=5)
            button(btn_box, "Kirim Tawaran", kirim_tawaran, bg=GREEN, fg="black").pack(side="left", padx=5)
            button(btn_box, "Tolak", lambda: ubah_status("ditolak"), bg=RED, fg="black").pack(side="left", padx=5)
        else:
            button(btn_box, "Hapus dari Daftar", sembunyikan, bg=PANEL, fg="black").pack(side="left", padx=5)
        button(btn_box, "Tutup", win.destroy, bg="black", fg="white").pack(side="left", padx=5)


class DataCareerApp(AuthPages, PelamarPages, HRPages):
    """Seluruh aplikasi. Setiap halaman adalah satu method."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("DataCareer")
        self.root.configure(bg=BG)
        center_window(self.root, 1100, 700)
        self.db = Database(DATA_FILE)
        self.current_user = None
        self.login_page()

    def run(self):
        self.root.mainloop()

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def center_box(self):
        # wadah kosong yang selalu tepat di tengah jendela
        box = tk.Frame(self.root, bg=BG)
        box.place(relx=0.5, rely=0.5, anchor="center")
        return box

    def navbar(self, active):
        bar = tk.Frame(self.root, bg=BG)
        bar.pack(fill="x", padx=20, pady=10)
        lbl(bar, "DataCareer", ("Georgia", 26)).pack(side="left", padx=(0, 30))
        if self.current_user.role == "Pelamar":
            tabs = [("Cari Loker", self.job_search_page), ("Tracker Lamaran", self.tracker_page)]
            profile_text = "👤 Profil saya"
        else:
            tabs = [("Publikasi Lowongan", self.my_jobs_page), ("Pelamar", self.applicants_page)]
            profile_text = "🏢 Profil Perusahaan"
        for text, page in tabs:
            bg = PANEL if text == active else BG
            tk.Button(bar, text=text, command=page, bg=bg, relief="flat",
                      font=("Arial", 13), cursor="hand2").pack(side="left", padx=8)
        bg = PANEL if active == "profil" else BG
        tk.Button(bar, text=profile_text, command=self.profile_page, bg=bg, relief="flat",
                  font=("Arial", 13), cursor="hand2").pack(side="right")

    def open_home(self):
        if self.current_user.role == "Pelamar":
            self.job_search_page()
        else:
            self.my_jobs_page()

    def logout(self):
        self.current_user = None
        self.login_page()


if __name__ == "__main__":
    app = DataCareerApp()
    app.run()
