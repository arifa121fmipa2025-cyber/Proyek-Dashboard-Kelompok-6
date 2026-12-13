from style import terapkan_tema, banner
import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy import bindparam, create_engine, text

st.set_page_config(page_title="Sakila Analytics", page_icon="🍿", layout="wide")
terapkan_tema()

# -- Koneksi & fungsi query --
@st.cache_resource
def get_engine():
    s = st.secrets["mysql"]
    return create_engine(
        f"mysql+pymysql://{s['user']}:{s['password']}@{s['host']}:{s['port']}/{s['database']}"
    )


@st.cache_data(ttl=600)
def q(sql, params=None):
    stmt = text(sql)
    for k, v in (params or {}).items():
        if isinstance(v, list):
            stmt = stmt.bindparams(bindparam(k, expanding=True))
    df = pd.read_sql(stmt, get_engine(), params=params)
    for kolom in ["pendapatan", "total_belanja", "persen", "persen_telat", "rata_hari_telat", "jumlah_telat"]:
        if kolom in df.columns:
            df[kolom] = df[kolom].astype(float)
    return df


# -- Filter (sidebar) --
banner("Analitik Penyewaan Film", "Ringkasan pendapatan, kategori film, dan pelanggan Sakila.", "🍿")
st.sidebar.header("Filter")

semua_store = q("SELECT store_id FROM store ORDER BY 1")["store_id"].tolist()
store = st.sidebar.multiselect("Store", semua_store, default=semua_store)

semua_kat = q("SELECT name FROM category ORDER BY 1")["name"].tolist()
kategori = st.sidebar.multiselect("Kategori film", semua_kat, default=semua_kat)

if not store or not kategori:
    st.warning("Pilih minimal satu store dan satu kategori di sidebar.")
    st.stop()

p = {"store": store, "kategori": kategori}

# Rantai JOIN yang dipakai bersama oleh semua query
DARI = """
    FROM payment p
    JOIN rental r         ON p.rental_id = r.rental_id
    JOIN inventory i      ON r.inventory_id = i.inventory_id
    JOIN film f           ON i.film_id = f.film_id
    JOIN film_category fc ON f.film_id = fc.film_id
    JOIN category c       ON fc.category_id = c.category_id
"""
WHERE = "WHERE i.store_id IN :store AND c.name IN :kategori"

# -- Query --
kpi = q(f"""
    SELECT SUM(p.amount) AS pendapatan, COUNT(DISTINCT p.rental_id) AS jumlah_sewa,
           COUNT(DISTINCT p.customer_id) AS jumlah_pelanggan
    {DARI} {WHERE}
""", p)

bulanan = q(f"""
    SELECT DATE_FORMAT(p.payment_date, '%Y-%m') AS bulan, SUM(p.amount) AS pendapatan
    {DARI} {WHERE}
    GROUP BY bulan ORDER BY bulan
""", p)

per_kategori = q(f"""
    SELECT c.name AS kategori, SUM(p.amount) AS pendapatan
    {DARI} {WHERE}
    GROUP BY c.name ORDER BY pendapatan DESC
""", p)

top_film = q(f"""
    SELECT f.title AS film, SUM(p.amount) AS pendapatan
    {DARI} {WHERE}
    GROUP BY f.title ORDER BY pendapatan DESC LIMIT 10
""", p)
top_film["film"] = top_film["film"].str.title()

per_negara = q(f"""
    SELECT co.country AS negara, SUM(p.amount) AS pendapatan
    {DARI}
    JOIN customer cu ON p.customer_id = cu.customer_id
    JOIN address a   ON cu.address_id = a.address_id
    JOIN city ci     ON a.city_id = ci.city_id
    JOIN country co  ON ci.country_id = co.country_id
    {WHERE}
    GROUP BY co.country ORDER BY pendapatan DESC LIMIT 10
""", p)

top_pelanggan = q(f"""
    SELECT CONCAT(cu.first_name, ' ', cu.last_name) AS pelanggan,
           COUNT(DISTINCT p.rental_id) AS jumlah_sewa, SUM(p.amount) AS total_belanja
    {DARI}
    JOIN customer cu ON p.customer_id = cu.customer_id
    {WHERE}
    GROUP BY cu.customer_id, cu.first_name, cu.last_name
    ORDER BY total_belanja DESC LIMIT 10
""", p)

# Rantai JOIN khusus durasi (mulai dari tabel rental, bukan payment)
DARI_SEWA = """
    FROM rental r
    JOIN inventory i      ON r.inventory_id = i.inventory_id
    JOIN film f           ON i.film_id = f.film_id
    JOIN film_category fc ON f.film_id = fc.film_id
    JOIN category c       ON fc.category_id = c.category_id
"""

durasi_kat = q(f"""
    SELECT c.name AS kategori,
           AVG(TIMESTAMPDIFF(HOUR, r.rental_date, r.return_date)) / 24 AS hari
    {DARI_SEWA} {WHERE} AND r.return_date IS NOT NULL
    GROUP BY c.name ORDER BY hari DESC
""", p)
durasi_kat["hari"] = durasi_kat["hari"].astype(float)
telat_kat = q(f"""
    SELECT c.name AS kategori,
           COUNT(*) AS total_sewa,
           SUM(CASE WHEN lama > f.rental_duration THEN 1 ELSE 0 END) AS jumlah_telat,
           ROUND(100 * SUM(CASE WHEN lama > f.rental_duration THEN 1 ELSE 0 END) / COUNT(*), 1) AS persen_telat,
           ROUND(AVG(CASE WHEN lama > f.rental_duration THEN lama - f.rental_duration END), 1) AS rata_hari_telat
    FROM (
        SELECT r.rental_id, r.inventory_id,
               TIMESTAMPDIFF(HOUR, r.rental_date, r.return_date) / 24 AS lama
        FROM rental r
        WHERE r.return_date IS NOT NULL
    ) r
    JOIN inventory i      ON r.inventory_id = i.inventory_id
    JOIN film f           ON i.film_id = f.film_id
    JOIN film_category fc ON f.film_id = fc.film_id
    JOIN category c       ON fc.category_id = c.category_id
    {WHERE}
    GROUP BY c.name ORDER BY persen_telat DESC
""", p)

di_atas_rata = q(f"""
    WITH belanja AS (
        SELECT cu.customer_id, SUM(p.amount) AS total_belanja
        {DARI}
        JOIN customer cu ON p.customer_id = cu.customer_id
        {WHERE}
        GROUP BY cu.customer_id
    )
    SELECT COUNT(*) AS jumlah,
           (SELECT AVG(total_belanja) FROM belanja) AS rata_rata
    FROM belanja
    WHERE total_belanja > (SELECT AVG(total_belanja) FROM belanja)
""", p)

per_toko = q(f"""
    WITH pendapatan_toko AS (
        SELECT i.store_id AS toko, SUM(p.amount) AS pendapatan
        {DARI} {WHERE}
        GROUP BY i.store_id
    )
    SELECT toko, pendapatan,
           RANK() OVER (ORDER BY pendapatan DESC) AS peringkat,
           ROUND(100 * pendapatan / SUM(pendapatan) OVER (), 1) AS persen
    FROM pendapatan_toko
    ORDER BY peringkat
""", p)

if kpi["jumlah_sewa"][0] == 0:
    st.warning("Tidak ada data untuk filter ini.")
    st.stop()

# ---------- KPI ----------
total = float(kpi["pendapatan"][0])
k1, k2, k3 = st.columns(3)
k1.metric("Total Pendapatan", f"${total:,.2f}")
k2.metric("Jumlah Penyewaan", f"{int(kpi['jumlah_sewa'][0]):,}")
k3.metric("Jumlah Pelanggan", f"{int(kpi['jumlah_pelanggan'][0]):,}")
st.divider()

# -- Grafik --
kiri, kanan = st.columns(2)
with kiri:
    fig_tren = px.bar(bulanan, x="bulan", y="pendapatan",
                      title="Tren Pendapatan Bulanan",
                      labels={"bulan": "Bulan", "pendapatan": "Pendapatan (USD)"})
    fig_tren.update_xaxes(type="category")
    st.plotly_chart(fig_tren, width="stretch")
    st.caption("Data Sakila hanya mencakup Mei–Agu 2005 dan Feb 2006. Bulan lain memang tidak ada transaksi.")
with kanan:
    st.plotly_chart(
        px.pie(per_kategori, names="kategori", values="pendapatan", hole=0.5,
               title="Kategori Film dengan Pendapatan Tertinggi",
               color_discrete_sequence=px.colors.qualitative.Alphabet),
        width="stretch")

kiri2, kanan2 = st.columns(2)
with kiri2:
    st.plotly_chart(
        px.bar(top_film.sort_values("pendapatan"), x="pendapatan", y="film",
               orientation="h", title="10 Film Paling Menguntungkan",
               labels={"film": "Film", "pendapatan": "Pendapatan (USD)"}),
        width="stretch")
with kanan2:
    st.plotly_chart(
        px.bar(
            per_negara.sort_values("pendapatan"),
            x="pendapatan",
            y="negara",
            orientation="h",
            title="10 Negara Penyumbang Pendapatan Terbesar",
            labels={
                "negara": "Negara Asal Pelanggan",
                "pendapatan": "Total Pendapatan (USD)"
            }
        ),
        width="stretch"
    )

# -- Tabel --
st.subheader("Top 10 Pelanggan")
st.dataframe(
    top_pelanggan, width="stretch", hide_index=True,
    column_config={
        "pelanggan": "Pelanggan",
        "jumlah_sewa": st.column_config.NumberColumn("Jumlah Sewa", format="%d"),
        "total_belanja": st.column_config.NumberColumn("Total Belanja", format="$%.2f"),
    })

st.subheader("Pendapatan per Toko")
st.dataframe(
    per_toko, width="stretch", hide_index=True,
    column_config={
        "toko": st.column_config.NumberColumn("Toko", format="%d"),
        "pendapatan": st.column_config.NumberColumn("Pendapatan", format="$%.2f"),
        "peringkat": st.column_config.NumberColumn("Peringkat", format="%d"),
        "persen": st.column_config.NumberColumn("Kontribusi", format="%.1f%%"),
    })
st.plotly_chart(
    px.bar(durasi_kat.sort_values("hari"), x="hari", y="kategori",
           orientation="h", title="Rata-rata Lama Penyewaan per Kategori Film",
           labels={"kategori": "Kategori", "hari": "Rata-rata durasi (hari)"}),
    width="stretch")
st.plotly_chart(
    px.bar(telat_kat.sort_values("persen_telat"), x="persen_telat", y="kategori",
           orientation="h", title="Keterlambatan Pengembalian Film per Kategori",
           labels={"kategori": "Kategori", "persen_telat": "Penyewaan terlambat (%)"}),
    width="stretch")

# -- Insight --
st.subheader("Insight")
kat_1 = per_kategori.iloc[0]
neg_1 = per_negara.iloc[0]
bln_1 = bulanan.loc[bulanan["pendapatan"].idxmax()]
tertinggi = telat_kat.iloc[0]
terendah = telat_kat.iloc[-1]
total_telat = telat_kat["jumlah_telat"].sum() / telat_kat["total_sewa"].sum()
n_atas = int(di_atas_rata["jumlah"][0])
rata_pelanggan = float(di_atas_rata["rata_rata"][0])
toko_1 = per_toko.iloc[0]
# Insight toko
if len(per_toko) == 2:
    a, b = per_toko.iloc[0], per_toko.iloc[1]
    selisih = (a["pendapatan"] - b["pendapatan"]) / b["pendapatan"]
    if selisih < 0.05:
        teks_toko = (f"Kedua toko hampir sama (Toko {int(a['toko'])} ${a['pendapatan']:,.2f} "
                     f"vs Toko {int(b['toko'])} ${b['pendapatan']:,.2f}, selisih {selisih:.1%}), "
                     f"jadi lokasi toko tidak membedakan pendapatan.")
    else:
        teks_toko = (f"Toko {int(a['toko'])} unggul {selisih:.1%} dari Toko {int(b['toko'])} "
                     f"(${a['pendapatan']:,.2f} vs ${b['pendapatan']:,.2f}).")
else:
    teks_toko = f"Hanya Toko {int(toko_1['toko'])} yang dipilih, sehingga perbandingan antar toko tidak tersedia."

# Insight kategori
n_kat = len(per_kategori)
porsi = kat_1["pendapatan"] / total
rata_porsi = 1 / n_kat
if n_kat == 1:
    teks_kat = f"Hanya satu kategori dipilih (**{kat_1['kategori']}**)."
elif porsi < rata_porsi * 1.25:
    teks_kat = (f"Kategori **{kat_1['kategori']}** terbesar dengan **{porsi:.1%}**, hanya sedikit di atas "
                f"rata-rata {rata_porsi:.2%} untuk {n_kat} kategori, jadi pendapatan tersebar merata.")
else:
    teks_kat = (f"Kategori **{kat_1['kategori']}** dominan dengan **{porsi:.1%}**, jauh di atas "
                f"rata-rata {rata_porsi:.2%} untuk {n_kat} kategori.")
st.markdown(f"""
- {teks_kat}
- Negara asal pelanggan dengan kontribusi pendapatan terbesar adalah **{neg_1['negara']}**, dengan total pendapatan sebesar **${neg_1['pendapatan']:,.2f}**.
- Pendapatan bulanan tertinggi terjadi pada **{bln_1['bulan']}** sebesar **${bln_1['pendapatan']:,.2f}**.
- Sekitar **{total_telat:.1%}** penyewaan dikembalikan melewati batas durasi sewa. Kategori **{tertinggi['kategori']}** paling sering terlambat (**{tertinggi['persen_telat']}%**) dan **{terendah['kategori']}** paling jarang (**{terendah['persen_telat']}%**), selisihnya hanya **{tertinggi['persen_telat'] - terendah['persen_telat']:.1f} poin**, jadi relatif merata.
- **{n_atas}** pelanggan berbelanja di atas rata-rata **${rata_pelanggan:,.2f}** per pelanggan (sesuai filter yang dipilih).
- {teks_toko}
""")

