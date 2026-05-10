"""
╔══════════════════════════════════════════════════════════════╗
║   DASHBOARD SEISMIK INDONESIA — UPGRADED v2.0               ║
║   Fitur: Data BMKG Real, Notifikasi, Mobile, Upload CSV     ║
║   Jalankan: streamlit run seismik_dashboard_v2.py           ║
╚══════════════════════════════════════════════════════════════╝
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import folium
from streamlit_folium import st_folium
import requests
import random
import math
import numpy as np
from datetime import datetime, timedelta
from io import StringIO
import json

# ── PAGE CONFIG ──────────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard Seismik Indonesia v2",
    page_icon="🌋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── CUSTOM CSS (Mobile-friendly + Dark) ──────────────────────────
st.markdown("""
<style>
    .stApp { background-color: #080c14; }
    .main .block-container {
        padding: 0.5rem 1rem 1rem 1rem;
        max-width: 100%;
    }

    /* Mobile responsive */
    @media (max-width: 768px) {
        .main .block-container { padding: 0.5rem !important; }
        h1 { font-size: 1.1rem !important; }
        .dashboard-header { padding: 12px !important; }
    }

    /* Metric cards */
    div[data-testid="metric-container"] {
        background: #0d1420;
        border: 1px solid #1e2d42;
        border-radius: 12px;
        padding: 12px 16px;
    }
    div[data-testid="metric-container"] label {
        color: #64748b !important;
        font-size: 10px !important;
        letter-spacing: 0.08em;
        text-transform: uppercase;
    }
    div[data-testid="metric-container"] div[data-testid="stMetricValue"] {
        font-size: 1.6rem !important;
        font-weight: 800 !important;
    }

    /* Header */
    .dashboard-header {
        background: #0d1420;
        border: 1px solid #1e2d42;
        border-left: 4px solid #f97316;
        border-radius: 12px;
        padding: 14px 20px;
        margin-bottom: 16px;
    }

    /* Alert box */
    .alert-box {
        background: rgba(239,68,68,0.1);
        border: 1px solid rgba(239,68,68,0.4);
        border-left: 4px solid #ef4444;
        border-radius: 10px;
        padding: 12px 16px;
        margin-bottom: 8px;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0%,100% { border-left-color: #ef4444; }
        50% { border-left-color: #f97316; }
    }

    .alert-title {
        color: #ef4444;
        font-weight: 700;
        font-size: 14px;
    }
    .alert-body {
        color: #e2e8f0;
        font-size: 12px;
        font-family: monospace;
        margin-top: 4px;
    }

    /* Section titles */
    .section-title {
        color: #94a3b8;
        font-size: 11px;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        font-family: monospace;
        margin-bottom: 8px;
        border-left: 3px solid #f97316;
        padding-left: 10px;
    }

    /* Source badge */
    .source-badge {
        display: inline-block;
        padding: 3px 10px;
        border-radius: 20px;
        font-size: 10px;
        font-family: monospace;
        font-weight: 700;
    }
    .badge-real {
        background: rgba(34,197,94,0.15);
        border: 1px solid rgba(34,197,94,0.4);
        color: #22c55e;
    }
    .badge-dummy {
        background: rgba(234,179,8,0.15);
        border: 1px solid rgba(234,179,8,0.4);
        color: #eab308;
    }
    .badge-csv {
        background: rgba(59,130,246,0.15);
        border: 1px solid rgba(59,130,246,0.4);
        color: #3b82f6;
    }

    /* Recent item */
    .quake-card {
        background: #0d1420;
        border: 1px solid #1e2d42;
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 8px;
    }

    #MainMenu, footer, header { visibility: hidden; }

    /* Sidebar */
    section[data-testid="stSidebar"] {
        background: #0d1420;
        border-right: 1px solid #1e2d42;
    }

    /* Upload area */
    .stFileUploader {
        background: #0d1420;
        border: 1px dashed #1e2d42;
        border-radius: 10px;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        background: #0d1420;
        border-bottom: 1px solid #1e2d42;
    }
    .stTabs [data-baseweb="tab"] {
        color: #64748b;
        font-size: 12px;
    }
    .stTabs [aria-selected="true"] {
        color: #f97316 !important;
        border-bottom: 2px solid #f97316 !important;
    }
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════
# 📡 FITUR 1: DATA REAL BMKG
# ══════════════════════════════════════════════════════
@st.cache_data(ttl=300)  # cache 5 menit
def fetch_bmkg_data():
    """Ambil data gempa real dari API BMKG."""
    try:
        # BMKG RSS Feed (public)
        url = "https://data.bmkg.go.id/DataMKG/TEWS/autogempa.json"
        r = requests.get(url, timeout=8)
        if r.status_code == 200:
            data = r.json()
            gem = data.get("Infogempa", {}).get("gempa", {})
            if gem:
                return [{
                    "ID": "BMKG-LIVE",
                    "Waktu": gem.get("Tanggal","") + " " + gem.get("Jam",""),
                    "Lokasi": gem.get("Wilayah",""),
                    "Wilayah": "Real BMKG",
                    "Lintang": float(gem.get("Lintang","0").replace("°LS","").replace("°LU","").replace(" LS","").replace(" LU","")),
                    "Bujur": float(gem.get("Bujur","0").replace("°BT","").replace(" BT","")),
                    "Kedalaman(km)": int(gem.get("Kedalaman","10 km").replace(" km","")),
                    "Magnitudo": float(gem.get("Magnitude",0)),
                    "Status": "🔴 KUAT" if float(gem.get("Magnitude",0))>=5 else "🟡 SEDANG",
                    "Sumber": "BMKG_REAL",
                    "_dt": datetime.now(),
                }]
    except Exception:
        pass

    # Fallback: BMKG list gempa terkini
    try:
        url2 = "https://data.bmkg.go.id/DataMKG/TEWS/gempaterkini.json"
        r2 = requests.get(url2, timeout=8)
        if r2.status_code == 200:
            data2 = r2.json()
            gempa_list = data2.get("Infogempa", {}).get("gempa", [])
            results = []
            for i, gem in enumerate(gempa_list[:15]):
                try:
                    lat_str = gem.get("Lintang","0")
                    lon_str = gem.get("Bujur","0")
                    lat = float(lat_str.replace("°LS","").replace("°LU","").replace(" LS","").replace(" LU","").strip())
                    if "LS" in lat_str: lat = -abs(lat)
                    lon = float(lon_str.replace("°BT","").replace(" BT","").strip())
                    mag = float(gem.get("Magnitude", 0))
                    depth_str = gem.get("Kedalaman","10 km").replace(" km","").strip()
                    depth = int(depth_str) if depth_str.isdigit() else 10

                    results.append({
                        "ID": f"BMKG-{str(i+1).zfill(3)}",
                        "Waktu": gem.get("Tanggal","") + " " + gem.get("Jam",""),
                        "Lokasi": gem.get("Wilayah",""),
                        "Wilayah": "Real BMKG",
                        "Lintang": lat,
                        "Bujur": lon,
                        "Kedalaman(km)": depth,
                        "Magnitudo": mag,
                        "Status": "🔴 KUAT" if mag>=5 else ("🟡 SEDANG" if mag>=3 else "🟢 LEMAH"),
                        "Sumber": "BMKG_REAL",
                        "_dt": datetime.now() - timedelta(hours=i),
                    })
                except Exception:
                    continue
            if results:
                return results
    except Exception:
        pass

    return None  # Gagal fetch


# ══════════════════════════════════════════════════════
# 🗂️ FITUR 2: PARSE CSV UPLOAD
# ══════════════════════════════════════════════════════
def parse_csv(uploaded_file):
    """Parse CSV yang diupload user."""
    try:
        df = pd.read_csv(uploaded_file)
        df.columns = df.columns.str.strip()

        # Auto-detect kolom
        col_map = {}
        for col in df.columns:
            cl = col.lower().strip()
            if any(x in cl for x in ["mag","magnitude","skala"]): col_map["Magnitudo"] = col
            elif any(x in cl for x in ["lat","lintang"]): col_map["Lintang"] = col
            elif any(x in cl for x in ["lon","bujur","long"]): col_map["Bujur"] = col
            elif any(x in cl for x in ["depth","dalam","kedalaman"]): col_map["Kedalaman(km)"] = col
            elif any(x in cl for x in ["loc","lokasi","place","region","wilayah"]): col_map["Lokasi"] = col
            elif any(x in cl for x in ["time","waktu","date","tanggal","datetime"]): col_map["Waktu"] = col

        records = []
        for i, row in df.iterrows():
            try:
                mag  = float(row[col_map.get("Magnitudo", df.columns[0])]) if "Magnitudo" in col_map else 3.0
                lat  = float(row[col_map.get("Lintang",   df.columns[1])]) if "Lintang"   in col_map else -2.5
                lon  = float(row[col_map.get("Bujur",     df.columns[2])]) if "Bujur"     in col_map else 118.0
                dep  = float(row[col_map.get("Kedalaman(km)", df.columns[3])]) if "Kedalaman(km)" in col_map else 10
                lok  = str(row[col_map["Lokasi"]]) if "Lokasi" in col_map else f"Lokasi {i+1}"
                wkt  = str(row[col_map["Waktu"]]) if "Waktu" in col_map else datetime.now().strftime("%d %b %Y %H:%M:%S")

                records.append({
                    "ID": f"CSV-{str(i+1).zfill(4)}",
                    "Waktu": wkt,
                    "Lokasi": lok,
                    "Wilayah": "CSV Upload",
                    "Lintang": lat,
                    "Bujur": lon,
                    "Kedalaman(km)": int(dep),
                    "Magnitudo": round(mag, 1),
                    "Status": "🔴 KUAT" if mag>=5 else ("🟡 SEDANG" if mag>=3 else "🟢 LEMAH"),
                    "Sumber": "CSV",
                    "_dt": datetime.now() - timedelta(hours=i),
                })
            except Exception:
                continue
        return pd.DataFrame(records), list(col_map.keys())
    except Exception as e:
        return None, str(e)


# ══════════════════════════════════════════════════════
# 📦 DATA DUMMY (fallback)
# ══════════════════════════════════════════════════════
@st.cache_data
def generate_dummy(n=80):
    random.seed(42)
    lokasi_data = [
        ("Banda Aceh, Aceh",5.55,95.32), ("Nias, Sumatera Utara",1.20,97.50),
        ("Padang, Sumatera Barat",-0.90,100.35), ("Bengkulu",-3.80,102.27),
        ("Lampung Selatan",-5.45,104.55), ("Selat Sunda",-6.10,105.80),
        ("Pangandaran, Jawa Barat",-7.68,108.65), ("Yogyakarta",-7.80,110.37),
        ("Malang, Jawa Timur",-8.17,112.91), ("Lombok, NTB",-8.65,116.32),
        ("Flores, NTT",-8.49,121.79), ("Laut Banda",-5.50,128.20),
        ("Maluku Tengah",-3.40,128.92), ("Ternate, Maluku Utara",0.78,127.37),
        ("Manokwari, Papua Barat",-0.86,134.08), ("Jayapura, Papua",-2.54,140.72),
        ("Sulawesi Utara",1.47,124.84), ("Palu, Sulawesi Tengah",-0.90,119.88),
        ("Makassar, Sulawesi Selatan",-5.14,119.43), ("Laut Jawa",-5.00,110.50),
    ]
    wil_map = {
        "Aceh":"Sumatera","Sumatera":"Sumatera","Padang":"Sumatera","Bengkulu":"Sumatera","Lampung":"Sumatera",
        "Jawa":"Jawa","Yogyakarta":"Jawa","Sunda":"Jawa",
        "NTB":"NTT/NTB","NTT":"NTT/NTB","Flores":"NTT/NTB","Lombok":"NTT/NTB",
        "Sulawesi":"Sulawesi","Palu":"Sulawesi","Makassar":"Sulawesi",
        "Banda":"Maluku","Maluku":"Maluku","Ternate":"Maluku",
        "Papua":"Papua","Manokwari":"Papua",
        "Laut":"Laut/Samudra",
    }
    def get_wil(n):
        for k,v in wil_map.items():
            if k.lower() in n.lower(): return v
        return "Lainnya"

    records = []
    base = datetime.now()
    for i in range(n):
        lok = random.choice(lokasi_data)
        mag = round(random.uniform(1.5,7.2),1)
        dep = random.randint(5,300)
        dt  = base - timedelta(days=random.randint(0,29),hours=random.randint(0,23),minutes=random.randint(0,59))
        records.append({
            "ID": f"EQ{str(i+1).zfill(4)}",
            "Waktu": dt.strftime("%d %b %Y %H:%M:%S"),
            "Lokasi": lok[0],
            "Wilayah": get_wil(lok[0]),
            "Lintang": round(lok[1]+random.uniform(-0.4,0.4),3),
            "Bujur": round(lok[2]+random.uniform(-0.4,0.4),3),
            "Kedalaman(km)": dep,
            "Magnitudo": mag,
            "Status": "🔴 KUAT" if mag>=6 else ("🟡 SEDANG" if mag>=4 else "🟢 LEMAH"),
            "Sumber": "DUMMY",
            "_dt": dt,
        })
    return pd.DataFrame(records).sort_values("_dt",ascending=False).reset_index(drop=True)


# ── HELPERS ──────────────────────────────────────────────────────
def mag_color(m):
    if m>=6: return "#ef4444"
    if m>=5: return "#f97316"
    if m>=4: return "#eab308"
    if m>=3: return "#3b82f6"
    return "#22c55e"

def mag_label(m):
    if m>=6: return "Kuat"
    if m>=5: return "Sedang-Kuat"
    if m>=4: return "Sedang"
    if m>=3: return "Ringan"
    return "Sangat Ringan"


# ══════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("### 🌋 Dashboard Seismik v2")
    st.markdown("---")

    # 📡 Sumber data
    st.markdown("**📡 Sumber Data**")
    use_bmkg = st.toggle("Gunakan Data Real BMKG", value=True)

    # 🗂️ Upload CSV
    st.markdown("**🗂️ Upload Data CSV**")
    uploaded_file = st.file_uploader(
        "Upload file CSV gempa",
        type=["csv"],
        help="Kolom: Magnitudo, Lintang, Bujur, Kedalaman, Lokasi, Waktu"
    )
    if uploaded_file:
        st.success("✅ File berhasil diupload!")

    st.markdown("---")
    st.markdown("**🎛️ Filter**")
    mag_range = st.slider("Magnitudo", 1.0, 8.0, (1.0, 8.0), 0.1)
    depth_range = st.slider("Kedalaman (km)", 0, 300, (0, 300), 10)
    days_back = st.slider("N hari terakhir", 1, 30, 30)

    st.markdown("---")

    # 🔔 Notifikasi setting
    st.markdown("**🔔 Notifikasi**")
    notif_threshold = st.slider("Alert jika Magnitudo ≥", 3.0, 8.0, 5.0, 0.1)
    notif_on = st.toggle("Aktifkan Notifikasi", value=True)

    st.markdown("---")
    st.markdown(f"""
    <div style='font-family:monospace;font-size:10px;color:#64748b;line-height:2'>
    🕐 {datetime.now().strftime('%H:%M:%S WIB')}<br>
    📅 {datetime.now().strftime('%d %B %Y')}
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════
# LOAD & MERGE DATA
# ══════════════════════════════════════════════════════
all_dfs = []
data_sources = []

# 1. BMKG Real
bmkg_status = "❌ Gagal"
if use_bmkg:
    bmkg_rows = fetch_bmkg_data()
    if bmkg_rows:
        df_bmkg = pd.DataFrame(bmkg_rows)
        all_dfs.append(df_bmkg)
        data_sources.append("bmkg")
        bmkg_status = f"✅ {len(df_bmkg)} data"
    else:
        bmkg_status = "⚠️ Tidak tersedia (pakai dummy)"

# 2. CSV Upload
csv_status = "—"
if uploaded_file:
    df_csv, csv_info = parse_csv(uploaded_file)
    if df_csv is not None and len(df_csv) > 0:
        all_dfs.append(df_csv)
        data_sources.append("csv")
        csv_status = f"✅ {len(df_csv)} baris"
    else:
        csv_status = f"❌ Error: {csv_info}"

# 3. Dummy (always include as base)
df_dummy = generate_dummy(80)
all_dfs.append(df_dummy)
data_sources.append("dummy")

# Merge semua
df_all = pd.concat(all_dfs, ignore_index=True) if all_dfs else df_dummy
df_all["_dt"] = pd.to_datetime(df_all["_dt"])
df_all = df_all.sort_values("_dt", ascending=False).reset_index(drop=True)

# Apply filter
cutoff = datetime.now() - timedelta(days=days_back)
mask = (
    (df_all["Magnitudo"] >= mag_range[0]) &
    (df_all["Magnitudo"] <= mag_range[1]) &
    (df_all["Kedalaman(km)"] >= depth_range[0]) &
    (df_all["Kedalaman(km)"] <= depth_range[1]) &
    (df_all["_dt"] >= cutoff)
)
dff = df_all[mask].copy()


# ══════════════════════════════════════════════════════
# 🔔 FITUR 3: NOTIFIKASI GEMPA M5+
# ══════════════════════════════════════════════════════
if notif_on:
    alert_quakes = dff[dff["Magnitudo"] >= notif_threshold].head(3)
    if len(alert_quakes) > 0:
        st.markdown(f"""
        <div style='background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.3);
                    border-radius:12px;padding:14px 18px;margin-bottom:16px'>
            <div style='color:#ef4444;font-weight:700;font-size:14px;margin-bottom:8px'>
                🔔 PERINGATAN — {len(alert_quakes)} Gempa ≥ M{notif_threshold:.1f} Terdeteksi
            </div>
        """, unsafe_allow_html=True)
        for _, row in alert_quakes.iterrows():
            c = mag_color(row["Magnitudo"])
            st.markdown(f"""
            <div style='display:flex;justify-content:space-between;align-items:center;
                        background:rgba(15,20,30,0.6);border-radius:8px;padding:8px 12px;margin-bottom:6px'>
                <div>
                    <span style='color:{c};font-weight:700;font-size:16px'>M {row['Magnitudo']}</span>
                    <span style='color:#e2e8f0;font-size:12px;margin-left:10px'>{row['Lokasi']}</span>
                </div>
                <div style='color:#64748b;font-size:10px;font-family:monospace'>{row['Waktu']}</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════
# HEADER
# ══════════════════════════════════════════════════════
col_h1, col_h2, col_h3 = st.columns([3,1,1])
with col_h1:
    st.markdown(f"""
    <div class="dashboard-header">
        <div style='display:flex;align-items:center;gap:14px'>
            <span style='font-size:2rem'>🌋</span>
            <div>
                <div style='color:#e2e8f0;font-size:1.2rem;font-weight:800;letter-spacing:-0.02em'>
                    Dashboard Seismik Indonesia v2.0
                </div>
                <div style='color:#64748b;font-size:11px;font-family:monospace;margin-top:3px'>
                    BMKG · {datetime.now().strftime('%d %B %Y, %H:%M WIB')}
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
with col_h2:
    st.markdown(f"""
    <div style='background:#0d1420;border:1px solid #1e2d42;border-radius:10px;padding:10px 14px;margin-top:4px'>
        <div style='color:#64748b;font-size:10px;font-family:monospace'>BMKG API</div>
        <div style='color:#e2e8f0;font-size:12px;margin-top:4px'>{bmkg_status}</div>
    </div>
    """, unsafe_allow_html=True)
with col_h3:
    st.markdown(f"""
    <div style='background:#0d1420;border:1px solid #1e2d42;border-radius:10px;padding:10px 14px;margin-top:4px'>
        <div style='color:#64748b;font-size:10px;font-family:monospace'>CSV Upload</div>
        <div style='color:#e2e8f0;font-size:12px;margin-top:4px'>{csv_status}</div>
    </div>
    """, unsafe_allow_html=True)


# ── METRICS ──────────────────────────────────────────────────────
c1,c2,c3,c4,c5 = st.columns(5)
with c1: st.metric("⚡ Total Gempa", len(dff))
with c2: st.metric("📊 Mag. Tertinggi", f"M {dff['Magnitudo'].max():.1f}" if len(dff) else "—")
with c3: st.metric("📈 Mag. Rata-rata", f"M {dff['Magnitudo'].mean():.1f}" if len(dff) else "—")
with c4: st.metric("🔴 Gempa Kuat ≥M5", len(dff[dff["Magnitudo"]>=5]))
with c5: st.metric("⬇️ Kedalaman Avg", f"{dff['Kedalaman(km)'].mean():.0f} km" if len(dff) else "—")

st.markdown("<br>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════
# TABS UTAMA
# ══════════════════════════════════════════════════════
tab1, tab2, tab3, tab4 = st.tabs(["🗺️ Peta & Terkini", "📊 Grafik Analisis", "📋 Data Tabel", "📡 Gelombang Seismik"])


# ─── TAB 1: PETA ────────────────────────────────────
with tab1:
    col_map, col_recent = st.columns([2,1])

    with col_map:
        st.markdown('<div class="section-title">🗺️ Peta Sebaran Gempa</div>', unsafe_allow_html=True)
        m = folium.Map(location=[-2.5,118], zoom_start=5, tiles="CartoDB dark_matter")

        for _, row in dff.iterrows():
            color = mag_color(row["Magnitudo"])
            radius = max(4, row["Magnitudo"]*4)
            sumber_label = "🔴 BMKG Real" if row.get("Sumber")=="BMKG_REAL" else ("🔵 CSV" if row.get("Sumber")=="CSV" else "⚪ Dummy")
            folium.CircleMarker(
                location=[row["Lintang"], row["Bujur"]],
                radius=radius,
                color=color, fill=True, fill_color=color,
                fill_opacity=0.6, weight=1.5,
                popup=folium.Popup(f"""
                    <div style='font-family:monospace;font-size:12px;min-width:200px'>
                        <b style='color:{color};font-size:16px'>M {row['Magnitudo']}</b><br>
                        📍 {row['Lokasi']}<br>
                        ⬇️ Kedalaman: {row['Kedalaman(km)']} km<br>
                        🕐 {row['Waktu']}<br>
                        {sumber_label}
                    </div>
                """, max_width=260),
                tooltip=f"M{row['Magnitudo']} — {row['Lokasi']}"
            ).add_to(m)

        # Legend
        legend = folium.Element("""
        <div style='position:fixed;bottom:20px;right:20px;background:#0d1420;border:1px solid #1e2d42;
                    border-radius:8px;padding:10px 14px;font-family:monospace;font-size:10px;color:#94a3b8;z-index:1000'>
            <b style='color:#e2e8f0'>MAGNITUDO</b><br>
            <span style='color:#ef4444'>●</span> ≥ 6.0<br>
            <span style='color:#f97316'>●</span> 5.0–5.9<br>
            <span style='color:#eab308'>●</span> 4.0–4.9<br>
            <span style='color:#3b82f6'>●</span> 3.0–3.9<br>
            <span style='color:#22c55e'>●</span> &lt; 3.0
        </div>""")
        m.get_root().html.add_child(legend)
        st_folium(m, width=None, height=420, returned_objects=[])

    with col_recent:
        st.markdown('<div class="section-title">⚡ Gempa Terkini</div>', unsafe_allow_html=True)
        for _, row in dff.head(10).iterrows():
            c = mag_color(row["Magnitudo"])
            src_badge = ""
            if row.get("Sumber") == "BMKG_REAL":
                src_badge = "<span style='background:rgba(34,197,94,0.15);color:#22c55e;border-radius:4px;padding:1px 6px;font-size:9px'>BMKG</span>"
            elif row.get("Sumber") == "CSV":
                src_badge = "<span style='background:rgba(59,130,246,0.15);color:#3b82f6;border-radius:4px;padding:1px 6px;font-size:9px'>CSV</span>"
            st.markdown(f"""
            <div class="quake-card" style='border-left:3px solid {c}'>
                <div style='display:flex;justify-content:space-between;align-items:center'>
                    <span style='color:{c};font-weight:800;font-size:16px'>M {row['Magnitudo']}</span>
                    <span style='color:#64748b;font-size:10px;font-family:monospace'>{row['Kedalaman(km)']} km</span>
                </div>
                <div style='color:#e2e8f0;font-size:12px;font-weight:600;margin:3px 0'>{row['Lokasi']}</div>
                <div style='color:#64748b;font-size:10px;font-family:monospace'>{row['Waktu']}</div>
                <div style='margin-top:5px'>{src_badge}</div>
            </div>
            """, unsafe_allow_html=True)


# ─── TAB 2: GRAFIK ──────────────────────────────────
with tab2:
    ch1, ch2 = st.columns(2)
    with ch1:
        st.markdown("**📅 Frekuensi Gempa per Hari**")
        if len(dff):
            dff2 = dff.copy()
            dff2["Tanggal"] = dff2["_dt"].dt.date
            daily = dff2.groupby("Tanggal").size().reset_index(name="Jumlah")
            fig1 = px.bar(daily, x="Tanggal", y="Jumlah",
                color="Jumlah", color_continuous_scale=["#3b82f6","#f97316","#ef4444"],
                template="plotly_dark")
            fig1.update_layout(paper_bgcolor="#0d1420",plot_bgcolor="#0d1420",
                coloraxis_showscale=False,margin=dict(l=10,r=10,t=10,b=10),height=250)
            st.plotly_chart(fig1, use_container_width=True, config={"displayModeBar":False})

    with ch2:
        st.markdown("**🍩 Distribusi Magnitudo**")
        if len(dff):
            bins = pd.cut(dff["Magnitudo"],bins=[0,2,3,4,5,6,10],labels=["<2","2-3","3-4","4-5","5-6","≥6"])
            md = bins.value_counts().sort_index().reset_index()
            md.columns = ["Kelas","Jumlah"]
            fig2 = px.pie(md,names="Kelas",values="Jumlah",hole=0.55,
                color_discrete_sequence=["#22c55e","#3b82f6","#eab308","#f97316","#ef4444","#dc2626"],
                template="plotly_dark")
            fig2.update_layout(paper_bgcolor="#0d1420",margin=dict(l=10,r=10,t=10,b=10),height=250)
            st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar":False})

    ch3, ch4 = st.columns(2)
    with ch3:
        st.markdown("**🏝️ Gempa per Wilayah**")
        if len(dff):
            bw = dff.groupby("Wilayah").size().sort_values(ascending=True).reset_index(name="Jumlah")
            fig3 = px.bar(bw,x="Jumlah",y="Wilayah",orientation="h",
                color="Jumlah",color_continuous_scale=["#3b82f6","#f97316"],
                template="plotly_dark")
            fig3.update_layout(paper_bgcolor="#0d1420",plot_bgcolor="#0d1420",
                coloraxis_showscale=False,margin=dict(l=10,r=10,t=10,b=10),height=250,yaxis_title=None)
            st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar":False})

    with ch4:
        st.markdown("**🔬 Magnitudo vs Kedalaman**")
        if len(dff):
            fig4 = px.scatter(dff,x="Kedalaman(km)",y="Magnitudo",
                color="Magnitudo",size="Magnitudo",
                color_continuous_scale=["#22c55e","#3b82f6","#eab308","#f97316","#ef4444"],
                hover_data=["Lokasi"],template="plotly_dark")
            fig4.update_layout(paper_bgcolor="#0d1420",plot_bgcolor="#0d1420",
                coloraxis_showscale=False,margin=dict(l=10,r=10,t=10,b=10),height=250)
            st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar":False})


# ─── TAB 3: TABEL ───────────────────────────────────
with tab3:
    col_s, col_dl = st.columns([3,1])
    with col_s:
        search = st.text_input("🔍 Cari lokasi...", placeholder="Aceh, Jawa, Sulawesi...")
    with col_dl:
        st.markdown("<br>", unsafe_allow_html=True)
        export_df = dff.drop(columns=["_dt"]).copy()
        csv_out = export_df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇️ Download CSV", csv_out,
            f"seismik_{datetime.now().strftime('%Y%m%d')}.csv",
            "text/csv", use_container_width=True)

    display_df = dff.drop(columns=["_dt"]).copy()
    if search:
        display_df = display_df[display_df["Lokasi"].str.contains(search, case=False, na=False)]

    st.dataframe(
        display_df,
        use_container_width=True, height=450,
        column_config={
            "Magnitudo": st.column_config.ProgressColumn("Magnitudo", min_value=0, max_value=8, format="M %.1f"),
            "Kedalaman(km)": st.column_config.NumberColumn("Kedalaman (km)", format="%d km"),
            "Lintang": st.column_config.NumberColumn("Lintang", format="%.3f°"),
            "Bujur": st.column_config.NumberColumn("Bujur", format="%.3f°"),
        },
        hide_index=True,
    )
    st.caption(f"Menampilkan {len(display_df)} dari {len(dff)} data")


# ─── TAB 4: GELOMBANG ───────────────────────────────
with tab4:
    st.markdown("**📡 Simulasi Gelombang Seismik — Stasiun BMKG**")

    col_w1, col_w2 = st.columns([1,3])
    with col_w1:
        selected_mag = st.slider("Simulasi Magnitudo", 1.0, 8.0, 5.0, 0.1)
        wave_type = st.radio("Tipe Gelombang", ["P-wave + S-wave", "P-wave only", "S-wave only"])
        st.info(f"""
        **Keterangan:**
        - **P-wave**: Gelombang primer, lebih cepat
        - **S-wave**: Gelombang sekunder, lebih kuat
        - Amplitudo ~ Magnitudo M{selected_mag}
        """)

    with col_w2:
        t = np.linspace(0, 80, 3000)
        amp = selected_mag / 4
        noise = np.random.normal(0, 0.015, len(t))

        p_wave = np.sin(2*np.pi*2.5*t) * np.exp(-0.04*t) * amp * 0.4
        s_wave = np.sin(2*np.pi*1.2*t) * np.exp(-0.025*(t-15)) * (t>15) * amp

        if wave_type == "P-wave only":
            signal = p_wave + noise
        elif wave_type == "S-wave only":
            signal = s_wave + noise
        else:
            signal = p_wave + s_wave + noise

        fig_w = go.Figure()
        fig_w.add_trace(go.Scatter(
            x=t, y=signal, mode="lines",
            line=dict(color="#f97316", width=1),
            fill="tozeroy", fillcolor="rgba(249,115,22,0.04)",
            name="Sinyal"
        ))
        fig_w.add_vline(x=8, line=dict(color="#3b82f6",width=1.5,dash="dash"),
            annotation_text="P-wave arrival", annotation_font_color="#3b82f6")
        fig_w.add_vline(x=20, line=dict(color="#ef4444",width=1.5,dash="dash"),
            annotation_text="S-wave arrival", annotation_font_color="#ef4444")
        fig_w.update_layout(
            paper_bgcolor="#0d1420", plot_bgcolor="#0d1420",
            margin=dict(l=10,r=10,t=30,b=10), height=300,
            xaxis=dict(title="Waktu (detik)", color="#64748b", gridcolor="#1e2d42"),
            yaxis=dict(title="Amplitudo", color="#64748b", gridcolor="#1e2d42"),
            showlegend=False,
        )
        st.plotly_chart(fig_w, use_container_width=True, config={"displayModeBar":False})

    # Info tambahan
    st.markdown("---")
    col_i1, col_i2, col_i3 = st.columns(3)
    with col_i1:
        st.metric("⚡ Kecepatan P-wave", "6–8 km/s")
    with col_i2:
        st.metric("🌊 Kecepatan S-wave", "3–5 km/s")
    with col_i3:
        p_s_gap = round(15 / (6-3.5), 1)
        st.metric("⏱️ P-S Time Gap", f"~{p_s_gap} detik")


# ── FOOTER ───────────────────────────────────────────────────────
st.markdown("---")
st.markdown(f"""
<div style='text-align:center;color:#475569;font-size:10px;font-family:monospace;padding:6px'>
    Dashboard Seismik Indonesia v2.0 · BMKG + CSV Upload + Notifikasi + Mobile Ready ·
    {datetime.now().strftime('%d %B %Y')}
</div>
""", unsafe_allow_html=True)