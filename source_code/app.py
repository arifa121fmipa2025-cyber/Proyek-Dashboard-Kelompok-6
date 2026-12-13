

import streamlit as st
import pandas as pd
import mysql.connector
import os
import plotly.express as px

# =====================================
# 1. KONFIGURASI HALAMAN
# =====================================

st.set_page_config(
    page_title="HR Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# =====================================
# 2. KONEKSI DATABASE
# =====================================

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="employees",
        port=3306
    )

@st.cache_data(ttl=300)
def load_data():
    conn = get_connection()

    query = """
    SELECT
        e.emp_no,
        e.gender,
        e.hire_date,
        d.dept_name,
        s.salary,
        t.title
    FROM employees e
    JOIN dept_emp de
        ON e.emp_no = de.emp_no
    JOIN departments d
        ON de.dept_no = d.dept_no
    JOIN salaries s
        ON e.emp_no = s.emp_no
    JOIN titles t
        ON e.emp_no = t.emp_no
    WHERE de.to_date = '9999-01-01'
      AND s.to_date = '9999-01-01'
      AND t.to_date = '9999-01-01'
    """

    try:
        df = pd.read_sql(query, conn)
    finally:
        conn.close()

    df["hire_date"] = pd.to_datetime(df["hire_date"])
    return df

# =====================================
# 3. MENGAMBIL DATA
# =====================================

df = load_data()

# =====================================
# 4. JUDUL DASHBOARD
# =====================================

st.title("📊 HR Analytics Dashboard")

st.write(
    "Dashboard analisis data karyawan, departemen, "
    "gender, dan penggajian perusahaan."
)

st.divider()

# =====================================
# 5. FILTER INTERAKTIF
# =====================================

st.sidebar.header("Filter Data")

pilihan_dept = st.sidebar.selectbox(
    "Pilih Departemen",
    ["Semua Departemen"] +
    sorted(df["dept_name"].unique().tolist())
)

pilihan_gender = st.sidebar.selectbox(
    "Pilih Gender",
    ["Semua Gender", "M", "F"]
)

# Menerapkan filter
df_filtered = df.copy()

if pilihan_dept != "Semua Departemen":
    df_filtered = df_filtered[
        df_filtered["dept_name"] == pilihan_dept
    ]

if pilihan_gender != "Semua Gender":
    df_filtered = df_filtered[
        df_filtered["gender"] == pilihan_gender
    ]

# =====================================
# 6. KPI
# =====================================

total_karyawan = df_filtered["emp_no"].nunique()

total_departemen = df_filtered["dept_name"].nunique()

rata_gaji = df_filtered["salary"].mean()

col1, col2, col3 = st.columns(3)

col1.metric(
    "Total Karyawan Aktif",
    f"{total_karyawan:,}"
)

col2.metric(
    "Jumlah Departemen",
    f"{total_departemen:,}"
)

col3.metric(
    "Rata-rata Gaji",
    f"${rata_gaji:,.2f}" if pd.notna(rata_gaji) else "-"
)

st.divider()

# =====================================
# 7. VISUALISASI DATA
# =====================================

st.subheader("Visualisasi Data Karyawan")

col1, col2 = st.columns(2)

# Grafik gender
with col1:
    df_gender = (
        df_filtered.groupby("gender")["emp_no"]
        .nunique()
        .reset_index(name="jumlah")
    )

    fig_gender = px.pie(
        df_gender,
        names="gender",
        values="jumlah",
        title="Komposisi Karyawan Berdasarkan Gender",
        hole=0.4
    )

    st.plotly_chart(
        fig_gender,
        use_container_width=True
    )

# Grafik departemen
with col2:
    df_dept = (
        df_filtered.groupby("dept_name")["emp_no"]
        .nunique()
        .reset_index(name="jumlah")
        .sort_values("jumlah", ascending=False)
    )

    fig_dept = px.bar(
        df_dept,
        x="dept_name",
        y="jumlah",
        title="Jumlah Karyawan per Departemen",
        labels={
            "dept_name": "Departemen",
            "jumlah": "Jumlah Karyawan"
        }
    )

    st.plotly_chart(
        fig_dept,
        use_container_width=True
    )

# Grafik perekrutan
df_hire = (
    df_filtered.groupby(
        df_filtered["hire_date"].dt.year
    )["emp_no"]
    .nunique()
    .reset_index(name="jumlah")
)

df_hire.rename(
    columns={"hire_date": "tahun"},
    inplace=True
)

fig_hire = px.line(
    df_hire,
    x="tahun",
    y="jumlah",
    markers=True,
    title="Jumlah Perekrutan Karyawan Berdasarkan Tahun"
)

st.plotly_chart(
    fig_hire,
    use_container_width=True
)

# =====================================
# 8. ANALISIS GAJI DAN JABATAN
# =====================================

st.divider()
st.subheader("Analisis Gaji dan Jabatan")

col1, col2 = st.columns(2)

# Grafik rata-rata gaji per departemen
with col1:

    df_salary_dept = (
        df_filtered.groupby("dept_name")["salary"]
        .mean()
        .reset_index(name="rata_gaji")
        .sort_values("rata_gaji", ascending=False)
    )

    fig_salary_dept = px.bar(
        df_salary_dept,
        x="dept_name",
        y="rata_gaji",
        title="Rata-rata Gaji per Departemen",
        labels={
            "dept_name": "Departemen",
            "rata_gaji": "Rata-rata Gaji ($)"
        }
    )

    st.plotly_chart(
        fig_salary_dept,
        use_container_width=True
    )

# Grafik jumlah karyawan berdasarkan jabatan
with col2:

    df_title = (
        df_filtered.groupby("title")["emp_no"]
        .nunique()
        .reset_index(name="jumlah")
        .sort_values("jumlah", ascending=False)
    )

    fig_title = px.bar(
        df_title,
        x="title",
        y="jumlah",
        title="Jumlah Karyawan Berdasarkan Jabatan",
        labels={
            "title": "Jabatan",
            "jumlah": "Jumlah Karyawan"
        }
    )

    st.plotly_chart(
        fig_title,
        use_container_width=True
    )

# Grafik rata-rata gaji berdasarkan gender
df_gender_salary = (
    df_filtered.groupby("gender")["salary"]
    .mean()
    .reset_index(name="rata_gaji")
)

fig_gender_salary = px.bar(
    df_gender_salary,
    x="gender",
    y="rata_gaji",
    title="Rata-rata Gaji Berdasarkan Gender",
    labels={
        "gender": "Gender",
        "rata_gaji": "Rata-rata Gaji ($)"
    }
)

st.plotly_chart(
    fig_gender_salary,
    use_container_width=True
)


# =====================================
# 8. TABEL DATA
# =====================================

st.subheader("Data Jumlah Karyawan per Departemen")

st.dataframe(
    df_dept,
    use_container_width=True,
    hide_index=True
)

# =====================================
# 9. INSIGHT ANALISIS
# =====================================

st.subheader("Insight Analisis")

st.write(
    f"1. Terdapat **{total_karyawan:,} karyawan aktif** "
    "pada data yang sesuai dengan filter."
)

if not df_dept.empty:
    dept_terbanyak = df_dept.iloc[0]

    st.write(
        f"2. Departemen dengan jumlah karyawan terbanyak "
        f"adalah **{dept_terbanyak['dept_name']}**, "
        f"dengan **{dept_terbanyak['jumlah']:,} karyawan**."
    )

if not df_filtered.empty:
    gender_count = df_filtered.groupby("gender")[
        "emp_no"
    ].nunique()

    gender_terbanyak = gender_count.idxmax()

    nama_gender = (
        "Laki-laki" if gender_terbanyak == "M"
        else "Perempuan"
    )

    st.write(
        f"3. Kelompok gender terbanyak adalah "
        f"**{nama_gender}**."
    )
else:
    st.info("Tidak ada data yang sesuai dengan filter.")

st.caption(
    "Sumber: MySQL Employees Sample Database"
)


