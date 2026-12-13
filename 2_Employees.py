import os
from urllib.parse import quote_plus

import pandas as pd
import plotly.express as px
import streamlit as st
from style import terapkan_tema, banner

from dotenv import load_dotenv
from sqlalchemy import create_engine, text

# ==========================================
# 1. PENGATURAN HALAMAN
# ==========================================

load_dotenv()

st.set_page_config(
    page_title="Dashboard Employees",
    page_icon="📊",
    layout="wide"
)
st.set_page_config(page_title="HR Analytics", layout="wide")
terapkan_tema()

banner("HR Analytics Employees", "Ringkasan data karyawan, departemen, jabatan, dan gaji.", "👥")
st.caption(
    "Analisis Sumber Daya Manusia dan Gaji Aktif "
    "berdasarkan database MySQL employees."
)

# ==========================================
# 2. KONEKSI DATABASE
# ==========================================

@st.cache_resource
def get_engine():
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = os.getenv("DB_PORT", "3306")
    user = os.getenv("DB_USER", "root")
    password = quote_plus(os.getenv("DB_PASSWORD", ""))
    db_name = os.getenv("DB_NAME", "employees")

    url = (
        f"mysql+pymysql://{user}:{password}"
        f"@{host}:{port}/{db_name}"
    )

    return create_engine(url, pool_pre_ping=True)


@st.cache_data(ttl=300)
def run_query(sql, params=None):
    engine = get_engine()

    with engine.connect() as conn:
        return pd.read_sql(
            text(sql),
            conn,
            params=params or {}
        )


# ==========================================
# 3. FILTER DEPARTEMEN DAN JABATAN
# ==========================================

try:
    df_dept = run_query("""
        SELECT DISTINCT dept_name
        FROM departments
        ORDER BY dept_name
    """)

    df_title = run_query("""
        SELECT DISTINCT title
        FROM titles
        WHERE to_date = '9999-01-01'
        ORDER BY title
    """)

    dept_options = ["Semua"] + df_dept["dept_name"].tolist()
    title_options = ["Semua"] + df_title["title"].tolist()

    col_f1, col_f2, col_f3 = st.columns([2, 2, 1])

    with col_f1:
        selected_dept = st.selectbox(
            "Filter Departemen",
            dept_options,
            key="emp_dept"
        )

    with col_f2:
        selected_title = st.selectbox(
            "Filter Jabatan",
            title_options,
            key="emp_title"
        )

    with col_f3:
        st.write("")
        st.write("")
        if st.button("Reset Filter"):
            st.session_state["emp_dept"] = "Semua"
            st.session_state["emp_title"] = "Semua"
            st.rerun()

    # ======================================
    # 4. KONDISI FILTER SQL
    # ======================================

    where_clauses = [
        "de.to_date = '9999-01-01'",
        "t.to_date = '9999-01-01'"
    ]

    params = {}

    if selected_dept != "Semua":
        where_clauses.append("d.dept_name = :dept_name")
        params["dept_name"] = selected_dept

    if selected_title != "Semua":
        where_clauses.append("t.title = :title_name")
        params["title_name"] = selected_title

    where_current = " AND ".join(where_clauses)

    where_salary = (
        where_current
        + " AND s.to_date = '9999-01-01'"
    )

    # ======================================
    # 5. KPI UTAMA
    # ======================================

    kpi_sql = f"""
    SELECT
        COUNT(DISTINCT e.emp_no) AS total_pegawai,
        COALESCE(ROUND(AVG(s.salary), 2), 0)
            AS rata_rata_gaji,
        COUNT(DISTINCT d.dept_no) AS jumlah_departemen
    FROM employees e
    JOIN dept_emp de
        ON e.emp_no = de.emp_no
    JOIN departments d
        ON de.dept_no = d.dept_no
    JOIN titles t
        ON e.emp_no = t.emp_no
    JOIN salaries s
        ON e.emp_no = s.emp_no
    WHERE {where_salary}
    """

    df_kpi = run_query(kpi_sql, params)

    total_pegawai = int(df_kpi.loc[0, "total_pegawai"])
    rata_rata_gaji = float(df_kpi.loc[0, "rata_rata_gaji"])
    jumlah_dept = int(df_kpi.loc[0, "jumlah_departemen"])

    st.subheader("Ringkasan Data Karyawan")

    k1, k2, k3 = st.columns(3)

    k1.metric(
        "Total Pegawai Aktif",
        f"{total_pegawai:,} orang"
    )

    k2.metric(
        "Rata-Rata Gaji Aktif",
        f"${rata_rata_gaji:,.2f}"
    )

    k3.metric(
        "Jumlah Departemen",
        f"{jumlah_dept:,} departemen"
    )

    st.divider()

    # ======================================
    # 6. VISUALISASI 1
    # RATA-RATA GAJI PER DEPARTEMEN
    # ======================================

    chart1_sql = f"""
    SELECT
        d.dept_name AS departemen,
        ROUND(AVG(s.salary), 2) AS rata_rata_gaji,
        COUNT(DISTINCT e.emp_no) AS jumlah_pegawai
    FROM employees e
    JOIN dept_emp de
        ON e.emp_no = de.emp_no
    JOIN departments d
        ON de.dept_no = d.dept_no
    JOIN titles t
        ON e.emp_no = t.emp_no
    JOIN salaries s
        ON e.emp_no = s.emp_no
    WHERE {where_salary}
    GROUP BY d.dept_no, d.dept_name
    ORDER BY rata_rata_gaji DESC
    """

    df_c1 = run_query(chart1_sql, params)

    # ======================================
    # 7. VISUALISASI 2
    # TREN GAJI TAHUNAN
    # ======================================

    chart2_sql = f"""
    SELECT
        YEAR(s.from_date) AS tahun,
        ROUND(AVG(s.salary), 2) AS rata_rata_gaji
    FROM employees e
    JOIN dept_emp de
        ON e.emp_no = de.emp_no
    JOIN departments d
        ON de.dept_no = d.dept_no
    JOIN titles t
        ON e.emp_no = t.emp_no
    JOIN salaries s
        ON e.emp_no = s.emp_no
    WHERE {where_current}
    GROUP BY YEAR(s.from_date)
    ORDER BY tahun
    """

    df_c2 = run_query(chart2_sql, params)

    # ======================================
    # 8. VISUALISASI 3
    # JUMLAH PEGAWAI PER JABATAN
    # ======================================

    chart3_sql = f"""
    SELECT
        t.title AS jabatan,
        COUNT(DISTINCT e.emp_no) AS jumlah_pegawai
    FROM employees e
    JOIN dept_emp de
        ON e.emp_no = de.emp_no
    JOIN departments d
        ON de.dept_no = d.dept_no
    JOIN titles t
        ON e.emp_no = t.emp_no
    WHERE {where_current}
    GROUP BY t.title
    ORDER BY jumlah_pegawai DESC
    """

    df_c3 = run_query(chart3_sql, params)

    # ======================================
    # 9. MENAMPILKAN GRAFIK
    # ======================================

    st.subheader("Visualisasi Data")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("**Rata-Rata Gaji per Departemen**")

        if not df_c1.empty:
            fig1 = px.bar(
                df_c1,
                x="departemen",
                y="rata_rata_gaji",
                hover_data=["jumlah_pegawai"],
                labels={
                    "departemen": "Departemen",
                    "rata_rata_gaji": "Rata-rata Gaji (USD)"
                }
            )

            fig1.update_layout(
                height=380,
                margin=dict(l=15, r=15, t=25, b=80)
            )
            fig1.update_xaxes(tickangle=-45)

            st.plotly_chart(fig1, width="stretch")

        else:
            st.info("Tidak ada data.")

    with c2:
        st.markdown("**Tren Rata-Rata Gaji Tahunan**")

        if not df_c2.empty:
            fig2 = px.line(
                df_c2,
                x="tahun",
                y="rata_rata_gaji",
                markers=True,
                labels={
                    "tahun": "Tahun",
                    "rata_rata_gaji": "Rata-rata Gaji (USD)"
                }
            )

            fig2.update_layout(
                height=380,
                margin=dict(l=15, r=15, t=25, b=60)
            )

            st.plotly_chart(fig2, width="stretch")

        else:
            st.info("Tidak ada data.")

    with c3:
        st.markdown("**Pegawai Aktif per Jabatan**")

        if not df_c3.empty:
            fig3 = px.bar(
                df_c3,
                x="jabatan",
                y="jumlah_pegawai",
                labels={
                    "jabatan": "Jabatan",
                    "jumlah_pegawai": "Jumlah Pegawai"
                }
            )

            fig3.update_layout(
                height=380,
                margin=dict(l=15, r=15, t=25, b=80)
            )
            fig3.update_xaxes(tickangle=-45)

            st.plotly_chart(fig3, width="stretch")

        else:
            st.info("Tidak ada data.")

    st.divider()

    # ======================================
    # 10. TABEL PEGAWAI
    # ======================================

    st.subheader("Tabel Rincian Pegawai Aktif")
    st.caption("Menampilkan 100 pegawai dengan gaji tertinggi.")

    table_sql = f"""
    SELECT
        e.emp_no AS id_pegawai,
        CONCAT(e.first_name, ' ', e.last_name)
            AS nama_pegawai,
        d.dept_name AS departemen,
        t.title AS jabatan,
        s.salary AS gaji_aktif_usd
    FROM employees e
    JOIN dept_emp de
        ON e.emp_no = de.emp_no
    JOIN departments d
        ON de.dept_no = d.dept_no
    JOIN titles t
        ON e.emp_no = t.emp_no
    JOIN salaries s
        ON e.emp_no = s.emp_no
    WHERE {where_salary}
    ORDER BY s.salary DESC
    LIMIT 100
    """

    df_tbl = run_query(table_sql, params)

    st.dataframe(
        df_tbl,
        width="stretch",
        hide_index=True
    )

    # ======================================
    # 11. INSIGHT BERDASARKAN DATA
    # ======================================

    st.divider()
    st.subheader("Insight Analisis Data")

    if not df_c1.empty and not df_c3.empty and not df_c2.empty:

        dept_tertinggi = df_c1.iloc[0]
        jabatan_terbanyak = df_c3.sort_values(
            "jumlah_pegawai",
            ascending=False
        ).iloc[0]

        tahun_terakhir = df_c2.iloc[-1]

        st.markdown(
            f"""
            **1. Departemen dengan rata-rata gaji tertinggi**

            Departemen **{dept_tertinggi['departemen']}**
            memiliki rata-rata gaji tertinggi sebesar
            **${dept_tertinggi['rata_rata_gaji']:,.2f}**.

            **2. Jabatan dengan jumlah pegawai terbanyak**

            Jabatan **{jabatan_terbanyak['jabatan']}**
            memiliki jumlah pegawai terbanyak, yaitu
            **{int(jabatan_terbanyak['jumlah_pegawai']):,} orang**.

            **3. Riwayat rata-rata gaji**

            Pada tahun **{int(tahun_terakhir['tahun'])}**,
            rata-rata gaji tercatat sebesar
            **${tahun_terakhir['rata_rata_gaji']:,.2f}**.
            """
        )

    else:
        st.info("Belum tersedia cukup data untuk membuat insight.")

    # ======================================
    # 12. 10 QUERY SQL UNTUK EKSPLORASI
    # ======================================

    st.divider()

    with st.expander("Eksplorasi 10 Query SQL"):

        query_list = {
            "1. Total pegawai aktif": f"""
                SELECT COUNT(DISTINCT e.emp_no) AS total_pegawai
                FROM employees e
                JOIN dept_emp de ON e.emp_no = de.emp_no
                JOIN departments d ON de.dept_no = d.dept_no
                JOIN titles t ON e.emp_no = t.emp_no
                WHERE {where_current}
            """,

            "2. Jumlah pegawai berdasarkan gender": f"""
                SELECT e.gender, COUNT(DISTINCT e.emp_no) AS jumlah
                FROM employees e
                JOIN dept_emp de ON e.emp_no = de.emp_no
                JOIN departments d ON de.dept_no = d.dept_no
                JOIN titles t ON e.emp_no = t.emp_no
                WHERE {where_current}
                GROUP BY e.gender
            """,

            "3. Jumlah pegawai per departemen": f"""
                SELECT d.dept_name, COUNT(DISTINCT e.emp_no) AS jumlah
                FROM employees e
                JOIN dept_emp de ON e.emp_no = de.emp_no
                JOIN departments d ON de.dept_no = d.dept_no
                JOIN titles t ON e.emp_no = t.emp_no
                WHERE {where_current}
                GROUP BY d.dept_name
                ORDER BY jumlah DESC
            """,

            "4. Rata-rata gaji per departemen": chart1_sql,

            "5. Statistik gaji aktif": f"""
                SELECT
                    MIN(s.salary) AS gaji_minimum,
                    MAX(s.salary) AS gaji_maksimum,
                    ROUND(AVG(s.salary), 2) AS rata_rata_gaji
                FROM employees e
                JOIN dept_emp de ON e.emp_no = de.emp_no
                JOIN departments d ON de.dept_no = d.dept_no
                JOIN titles t ON e.emp_no = t.emp_no
                JOIN salaries s ON e.emp_no = s.emp_no
                WHERE {where_salary}
            """,

            "6. Jumlah pegawai per jabatan": chart3_sql,

            "7. Jumlah pegawai berdasarkan tahun perekrutan": f"""
                SELECT
                    YEAR(e.hire_date) AS tahun,
                    COUNT(DISTINCT e.emp_no) AS jumlah_pegawai
                FROM employees e
                JOIN dept_emp de ON e.emp_no = de.emp_no
                JOIN departments d ON de.dept_no = d.dept_no
                JOIN titles t ON e.emp_no = t.emp_no
                WHERE {where_current}
                GROUP BY YEAR(e.hire_date)
                ORDER BY tahun
            """,

            "8. Tren rata-rata gaji berdasarkan tahun": chart2_sql,

            "9. Sepuluh pegawai dengan gaji tertinggi": f"""
                SELECT
                    e.emp_no,
                    CONCAT(e.first_name, ' ', e.last_name) AS nama,
                    s.salary
                FROM employees e
                JOIN dept_emp de ON e.emp_no = de.emp_no
                JOIN departments d ON de.dept_no = d.dept_no
                JOIN titles t ON e.emp_no = t.emp_no
                JOIN salaries s ON e.emp_no = s.emp_no
                WHERE {where_salary}
                ORDER BY s.salary DESC
                LIMIT 10
            """,

            "10. Ringkasan pegawai dan gaji per jabatan": f"""
                SELECT
                    t.title,
                    COUNT(DISTINCT e.emp_no) AS jumlah_pegawai,
                    ROUND(AVG(s.salary), 2) AS rata_rata_gaji
                FROM employees e
                JOIN dept_emp de ON e.emp_no = de.emp_no
                JOIN departments d ON de.dept_no = d.dept_no
                JOIN titles t ON e.emp_no = t.emp_no
                JOIN salaries s ON e.emp_no = s.emp_no
                WHERE {where_salary}
                GROUP BY t.title
                ORDER BY jumlah_pegawai DESC
            """
        }

        selected_query = st.selectbox(
            "Pilih query SQL",
            list(query_list.keys())
        )

        result_query = run_query(
            query_list[selected_query],
            params
        )

        st.dataframe(
            result_query,
            width="stretch",
            hide_index=True
        )

except Exception as e:
    st.error(f"Terjadi kesalahan: {e}")
