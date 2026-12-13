import streamlit as st
import plotly.express as px

PALET = ["#E0489B", "#9B6BFF", "#FF9ACB", "#6C4AB6", "#C9A7FF", "#FFC2E0"]


def terapkan_tema():
    px.defaults.color_discrete_sequence = PALET
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Fredoka:wght@400;600;700&display=swap');

    h1, h2, h3, .banner { font-family: 'Fredoka', sans-serif !important; }

    .stApp {
        background-image: radial-gradient(#C9A7FF55 2px, transparent 2px);
        background-size: 28px 28px;
    }

    [data-testid="stSidebar"] { border-right: 3px solid #4B2E83; }

    .banner {
        background: linear-gradient(120deg, #E0489B, #9B6BFF);
        border: 3px solid #4B2E83;
        border-radius: 18px;
        box-shadow: 6px 6px 0 #4B2E83;
        padding: 22px 28px;
        margin-bottom: 24px;
    }
    .banner h1 { color: #fff !important; margin: 0; padding: 0; font-size: 2rem; }
    .banner p  { color: #FFEAF6; margin: 6px 0 0 0; }

    [data-testid="stMetric"] {
        background: #FFE9F5;
        border: 3px solid #4B2E83;
        border-radius: 14px;
        box-shadow: 5px 5px 0 #4B2E83;
        padding: 14px 18px;
    }
    [data-testid="stMetricValue"] { color: #E0489B; font-weight: 800; }

    div[data-testid="stPlotlyChart"] {
        background: #FFFAFD;
        border: 3px solid #4B2E83;
        border-radius: 14px;
        box-shadow: 5px 5px 0 #4B2E83;
        padding: 8px;
    }

    span[data-baseweb="tag"] {
        background: #9B6BFF !important;
        color: #fff !important;
        border-radius: 8px !important;
    }
     /* Sidebar gradasi */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #FFE0F0, #E6D6FF) !important;
    }

    /* Efek hover kartu KPI dan grafik */
    [data-testid="stMetric"], div[data-testid="stPlotlyChart"] {
        transition: transform .2s, box-shadow .2s;
    }
    [data-testid="stMetric"]:hover, div[data-testid="stPlotlyChart"]:hover {
        transform: translate(-3px, -3px);
        box-shadow: 8px 8px 0 #4B2E83;
    }

    /* Dekorasi melayang di pojok layar */
    .stApp::before {
        content: "✨"; position: fixed; top: 90px; right: 60px;
        font-size: 42px; opacity: .7; pointer-events: none; z-index: 0;
        animation: melayang 4s ease-in-out infinite;
    }
    .stApp::after {
        content: "🌸"; position: fixed; bottom: 50px; right: 90px;
        font-size: 38px; opacity: .7; pointer-events: none; z-index: 0;
        animation: melayang 5s ease-in-out infinite;
    }
    @keyframes melayang {
        0%, 100% { transform: translateY(0) rotate(0deg); }
        50% { transform: translateY(-14px) rotate(10deg); }
    }

    /* Subjudul bergaris putus-putus */
    h2, h3 { border-bottom: 3px dotted #C9A7FF; padding-bottom: 6px; }

    /* Tombol link halaman (di Home) */
    [data-testid="stPageLink"] a {
        background: #FFE9F5;
        border: 3px solid #4B2E83;
        border-radius: 12px;
        box-shadow: 4px 4px 0 #4B2E83;
        padding: 8px 16px;
        transition: transform .2s;
    }
    [data-testid="stPageLink"] a:hover {
        transform: translate(-2px, -2px);
        background: #FFC2E0;
    }

    /* Tabel */
    [data-testid="stDataFrame"] {
        border: 3px solid #4B2E83;
        border-radius: 14px;
        box-shadow: 5px 5px 0 #4B2E83;
        overflow: hidden;
    }   
    </style>
    """, unsafe_allow_html=True)


def banner(judul, sub="", ikon="🎬"):
    st.markdown(
        f'<div class="banner"><h1>{ikon} {judul}</h1><p>{sub}</p></div>',
        unsafe_allow_html=True,
    )
