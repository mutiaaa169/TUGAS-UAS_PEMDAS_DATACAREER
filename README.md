# TUGAS-UAS_PEMDAS_DATACAREER
# DataCareer: Aplikasi Lowongan Kerja Bidang Data Science

Aplikasi desktop berbasis antarmuka grafis (GUI) menggunakan Python dan Tkinter yang mempertemukan pencari kerja di bidang *Data Science* dengan pihak rekruter (HR Perusahaan) dalam satu sistem terpadu.

Proyek ini disusun untuk memenuhi Tugas Proyek Ujian Akhir Semester (UAS) mata kuliah **Pemrograman Dasar**, Program Studi S1 Sains Data, Fakultas Matematika dan Ilmu Pengetahuan Alam, Universitas Negeri Surabaya (2026)[cite: 1, 2].

---

## Anggota Kelompok
* **Mutia Latifah** (26031554170)
* **Maitsa Syakira** (26031554028)
* **Fidhla Nuru' Aisyah** (26031554055)[cite: 1]

**Dosen Pengampu:**
* Dr. Atik Wintarti, M.Kom.
* Siska Puspitaningsih, S.Kom., M.Kom.[cite: 1]

---

## Fitur Utama

### 1. Pelamar (Job Seeker)
* **Cari Lowongan & Filter:** Mencari lowongan aktif berdasarkan keahlian teknis (*Python, SQL, R, Machine Learning, Tableau, Power BI, Statistika*), mode kerja (*On-site, Hybrid, Remote*), dan domisili[cite: 5, 9].
* **Detail & Lamar Pekerjaan:** Melihat kualifikasi, gaji, dan kuota lowongan, serta mengirimkan lamaran dengan melampirkan CV (`.pdf`) dan tautan portofolio[cite: 9].
* **Tracker Lamaran:** Memantau status seleksi secara langsung (*Lamaran Terkirim, Undangan Interview, Mendapatkan Tawaran, Diterima, Ditolak,* hingga *Dibatalkan Otomatis*) serta menerima atau menolak tawaran kerja[cite: 9, 10].
* **Manajemen Profil:** Mengelola data diri, pendidikan terakhir, domisili, dan daftar keahlian[cite: 9].

### 2. HR Perusahaan (Recruiter)
* **Publikasi & Kelola Lowongan:** Membuat lowongan baru lengkap dengan kuota penerimaan, mengedit detail, serta menutup atau membuka kembali lowongan[cite: 9, 15].
* **Seleksi Pelamar:** Meninjau profil kandidat, membuka berkas CV (`.pdf`) dan portofolio, memanggil kandidat untuk *interview*, menolak lamaran, atau mengirimkan tawaran kerja[cite: 9, 15].
* **Profil Perusahaan:** Mengelola informasi perusahaan (nama, industri, ukuran perusahaan, lokasi, dan deskripsi)[cite: 9].

---

## Struktur Program
Program disusun secara modular ke dalam lima berkas Python:
* `main.py` — Titik masuk utama (*entry point*) aplikasi dan pengatur navigasi antarhalaman.
* `database.py` — Model data (`User`, `Job`, `Application`) dan pengelolaan penyimpanan lokal (`datacareer_data.json`).
* `ui_auth.py` — Antarmuka autentikasi pengguna (*Login*, *Sign Up*, dan *Forgot Password*).
* `ui_pelamar.py` — Antarmuka seluruh fitur untuk peran Pelamar.
* `ui_hr.py` — Antarmuka seluruh fitur untuk peran HR Perusahaan.

---

## Cara Menjalankan Aplikasi

1. **Prasyarat:** Pastikan **Python 3** sudah terpasang di komputer Anda (pustaka `tkinter`, `json`, dan `os` sudah tersedia secara bawaan di Python)[cite: 7, 14].
2. **Unduh / Clone Repositori:**
   ```bash
   git clone [https://github.com/USERNAME-ANDA/NAMA-REPO-ANDA.git](https://github.com/USERNAME-ANDA/NAMA-REPO-ANDA.git)
   cd NAMA-REPO-ANDA
