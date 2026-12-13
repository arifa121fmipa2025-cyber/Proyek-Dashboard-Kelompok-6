# Dashboard Analitik Sakila dan Employees

## Deskripsi Proyek

Dashboard Analitik Sakila dan Employees merupakan aplikasi dashboard interaktif berbasis Streamlit yang menggunakan dua database relasional MySQL, yaitu Sakila dan Employees.

Database Sakila digunakan untuk menganalisis data penyewaan film, pendapatan, kategori film, pelanggan, dan toko. Sementara itu, database Employees digunakan untuk menganalisis data karyawan, departemen, jabatan, dan gaji.

Proyek ini dikembangkan untuk memenuhi tugas Project Akhir mata kuliah Basis Data.

## Isi Aplikasi

Aplikasi terdiri atas tiga bagian utama:

### 1. Overview

Halaman utama yang menampilkan pengenalan proyek, tujuan pengembangan dashboard, serta identitas kelompok.

### 2. Dashboard Sakila

Dashboard Sakila menyajikan analisis data penyewaan film dan pendapatan. Beberapa analisis yang tersedia meliputi:

- Analisis pendapatan dan jumlah penyewaan.
- Analisis pendapatan berdasarkan kategori film.
- Analisis tren pendapatan bulanan.
- Analisis 10 film dengan pendapatan tertinggi.
- Analisis 10 negara dengan pendapatan terbesar.
- Analisis 10 pelanggan berdasarkan total belanja.
- Analisis rata-rata durasi penyewaan.
- Analisis keterlambatan pengembalian film.
- Analisis pendapatan dan kontribusi setiap toko.
- Penyajian insight berdasarkan hasil analisis.

### 3. Dashboard Employees

Dashboard Employees menyajikan analisis data karyawan, departemen, jabatan, dan gaji. Dashboard ini menyediakan filter departemen dan jabatan serta beberapa visualisasi, antara lain:

- KPI total pegawai aktif, rata-rata gaji aktif, dan jumlah departemen.
- Grafik rata-rata gaji per departemen.
- Grafik tren rata-rata gaji tahunan.
- Grafik jumlah pegawai per jabatan.
- Tabel rincian 100 pegawai aktif dengan gaji tertinggi.
- Insight analisis data karyawan.
- Fitur eksplorasi 10 query SQL.

## Teknologi yang Digunakan

- Python
- Streamlit
- MySQL
- Pandas
- Plotly
- SQLAlchemy
- PyMySQL
- Python-dotenv

## Prasyarat

Sebelum menjalankan aplikasi, pastikan perangkat telah memiliki:

- Python.
- MySQL Server, misalnya melalui XAMPP.
- Database Sakila dan Employees yang telah diimpor ke MySQL.
- Library Python yang dibutuhkan aplikasi.

## Instalasi dan Konfigurasi

### 1. Mengunduh Repository

Clone repository menggunakan perintah:

```bash
git clone https://github.com/arifa121fmipa2025-cyber/Dashboard-Analitik-Sakila-Employees.git
```

Masuk ke folder repository:

```bash
cd Dashboard-Analitik-Sakila-Employees
```

### 2. Membuat Virtual Environment

Windows:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Memasang Library

Pasang library yang dibutuhkan menggunakan perintah:

```bash
pip install streamlit pandas plotly sqlalchemy pymysql python-dotenv
```

### 4. Konfigurasi Database

Konfigurasi koneksi database dilakukan sesuai panduan pada file `README_KONFIGURASI.md`.

Pastikan database Sakila dan Employees telah tersedia dan MySQL Server dalam keadaan aktif.

Catatan keamanan: konfigurasi database yang berisi password atau kredensial bersifat lokal. Jangan mengunggah file kredensial ke repository GitHub. Gunakan file contoh konfigurasi yang tersedia sebagai acuan.

## Menjalankan Aplikasi

Pastikan MySQL Server telah berjalan dan konfigurasi database sudah sesuai.

Jalankan aplikasi menggunakan perintah:

```bash
streamlit run Home.py
```

Kemudian buka alamat localhost yang ditampilkan pada terminal melalui browser.

## Struktur Repository

```text
Dashboard-Analitik-Sakila-Employees/
├── .streamlit/
│   └── config.toml
├── pages/
│   └── pages/
│       ├── 1_Sakila.py
│       └── 2_Employees.py
├── queries/
│   ├── employees.sql
│   └── sakila_queries.sql
├── .env.example
├── .gitignore
├── Home.py
├── app.py
├── style.py
└── README_KONFIGURASI.md
```

## Query SQL

Kumpulan query SQL yang digunakan dalam analisis dashboard tersedia pada folder `queries/`. Query tersebut mencakup analisis pada database Sakila dan Employees.

## Keamanan

Password, token, dan kredensial database tidak dicantumkan secara langsung dalam source code yang dikumpulkan. Konfigurasi koneksi database dilakukan secara lokal sesuai panduan yang tersedia.

## Tautan Repository

[Dashboard Analitik Sakila dan Employees - GitHub](https://github.com/arifa121fmipa2025-cyber/Dashboard-Analitik-Sakila-Employees)
