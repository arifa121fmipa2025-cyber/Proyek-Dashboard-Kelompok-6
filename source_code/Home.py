import streamlit as st
from style import terapkan_tema, banner

st.set_page_config(page_title="Database Analytics Dashboard", layout="wide")
terapkan_tema()

banner("Database Analytics Dashboard",
       "Visualisasi dan Analisis Pada Data Rental Film (Sakila) dan Data Karyawan (Employees)")


st.divider()
st.subheader("Pilih dashboard")

kiri, kanan = st.columns(2)
with kiri:
    st.markdown("### Sakila")
    st.write("Menyediakan analisis mengenai penyewaan film, pelanggan, kategori film, pendapatan, dan transaksi pembayaran.")
    st.page_link("pages/1_Sakila.py", label="Buka dashboard Sakila")
with kanan:
    st.markdown("### Employees")
    st.write("Menyajikan analisis data karyawan, departemen, jabatan, serta riwayat dan distribusi gaji.")
    st.page_link("pages/2_Employees.py", label="Buka dashboard Employees")

st.divider()
st.subheader("Tujuan Proyek")
st.markdown("""
- Menganalisis data penyewaan film pada database *Sakila*: pendapatan, kategori film, pelanggan, dan keterlambatan pengembalian.
- Menganalisis data kepegawaian pada database *Employees*: pegawai, departemen, jabatan, dan gaji.
- Menyajikan hasil analisis SQL dalam dashboard interaktif yang mudah dipahami, lengkap dengan KPI, grafik, tabel, dan insight.
""")

st.divider()
st.subheader("Identitas Kelompok")
st.markdown("""
1. *Erlin Alviana Hardhani*       25031030053 
2. *Arifa Ninda Wurinta*          25031030068 
3. *Adin Happy Aulia Salma*       25031030070
4. *Farraninda Heraini H*         25031030103 
""")
st.toast("Selamat datang di dashboard kami! 🎉")
