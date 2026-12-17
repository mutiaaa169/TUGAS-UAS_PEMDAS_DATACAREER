import tkinter as tk
from tkinter import messagebox
from database import (BG, PANEL, GREEN, RED, FONT, BOLD, BIG,
                      MODES, SKILL_ROWS, JOB_LEFT, JOB_RIGHT, Job,
                      center_window, lbl, entry, button, chip, scroll_area)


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