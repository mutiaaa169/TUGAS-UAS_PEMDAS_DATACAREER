import tkinter as tk
from tkinter import messagebox, filedialog
from database import (BG, PANEL, GREEN, RED, FONT, BOLD, BIG,
                      MODE_ROWS, SKILL_ROWS, Application,
                      center_window, lbl, entry, button, chip, scroll_area, filter_buttons)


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
