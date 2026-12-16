import tkinter as tk
from tkinter import messagebox
from database import BG, PANEL, RED, FONT, BOLD, BIG, HR, Pelamar, lbl, entry, button


class AuthPages:
    # ----- login, reset password, sign up -----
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
            user.password = e_new.get()      # ganti password pada objek
            self.db.save()                   # simpan ke datacareer_data.json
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
            # membuat objek sesuai peran yang dipilih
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

    # ----- profil -----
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
                e.config(state="readonly")   # email tidak bisa diubah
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