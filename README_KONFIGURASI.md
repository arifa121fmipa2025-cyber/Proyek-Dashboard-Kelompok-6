# Pengaturan Kredensial Database

Source code ini tidak menyertakan file kredensial aktif.

## Dashboard Sakila (Streamlit)
1. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml` di komputer lokal.
2. Isi host, port, username, password, dan nama database sesuai konfigurasi MySQL lokal.
3. Jangan unggah `.streamlit/secrets.toml` ke GitHub atau sertakan dalam source code yang dikumpulkan.

## Dashboard Employees
1. Salin `.env.example` menjadi `.env` di komputer lokal.
2. Isi variabel `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, dan `DB_NAME` sesuai database lokal.
3. Jangan unggah `.env` ke GitHub atau sertakan dalam source code yang dikumpulkan.

File `.gitignore` sudah mengabaikan `.env` dan `.streamlit/secrets.toml`.
