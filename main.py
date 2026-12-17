import atexit
import tkinter as tk
from database import BG, PANEL, DATA_FILE, Database, center_window, lbl
from ui_auth import AuthPages
from ui_pelamar import PelamarPages
from ui_hr import HRPages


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
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        atexit.register(self.safe_save)
        self.autosave()

    def run(self):
        try:
            self.root.mainloop()
        except KeyboardInterrupt:
            pass
        finally:
            self.safe_save()

    AUTOSAVE_MS = 5000

    def safe_save(self):
        try:
            self.db.save()
        except Exception as e:
            print("Gagal menyimpan data:", e)

    def autosave(self):
        self.safe_save()
        self.root.after(self.AUTOSAVE_MS, self.autosave)

    def on_close(self):
        self.safe_save()
        self.root.destroy()

    def clear(self):
        for w in self.root.winfo_children():
            w.destroy()

    def center_box(self):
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