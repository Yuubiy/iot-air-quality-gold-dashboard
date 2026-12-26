from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st
st.set_page_config(page_title='IoT Air Quality - Gold Node', layout='wide')
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(160deg, #0b1220 0%, #0f1b2d 55%, #0b1526 100%); color: #e6edf7; }
section[data-testid="stSidebar"] { background-color: #0d1626; border-right: 1px solid #1e2c44; }
section[data-testid="stSidebar"] * { color: #c9d6ea; }
div[role="radiogroup"] label { background: transparent; border: 1px solid transparent; border-radius: 10px; padding: 10px 14px; margin-bottom: 6px; transition: background 0.15s ease; }
div[role="radiogroup"] label:hover { background: #16263f; }
div[role="radiogroup"] label:has(input:checked) { background: linear-gradient(90deg, #2563eb, #1d4ed8); border-color: #3b82f6; box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35); }
div[role="radiogroup"] label p { font-family: 'Inter', sans-serif; font-size: 14px; font-weight: 500; color: #c9d6ea; }
div[role="radiogroup"] label:has(input:checked) p { color: #ffffff; font-weight: 600; }
div[role="radiogroup"] label > div:first-child { display: none; }
.app-head { background: linear-gradient(120deg, #12233f 0%, #0e1a30 70%); border: 1px solid #22375a; border-left: 5px solid #38bdf8; border-radius: 16px; padding: 26px 30px; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35); }
.app-title { font-family: 'Inter', sans-serif; font-size: 30px; font-weight: 800; letter-spacing: 0.5px; color: #ffffff; margin: 0; }
.app-sub { color: #93a7c4; margin-top: 8px; font-size: 15px; }
h2, h3 { font-family: 'Inter', sans-serif; font-weight: 700; color: #e6edf7; }
div[data-testid="stMetric"] { background-color: #111e33; border: 1px solid #22375a; border-radius: 14px; padding: 16px; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25); }
div[data-testid="stMetric"] label { font-family: 'Inter', sans-serif; font-size: 12px; font-weight: 600; letter-spacing: 0.6px; text-transform: uppercase; color: #93a7c4; }
div[data-testid="stMetric"] div[data-testid="stMetricValue"] { color: #ffffff; font-weight: 700; }
div[data-testid="stMetricValue"] { font-size: 26px; }
.stDataFrame { border: 1px solid #22375a; border-radius: 12px; overflow: hidden; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)
BASE = Path(__file__).parent
def find_file(name):
    for p in [BASE / 'output' / name, BASE / name]:
        if p.exists():
            return p
    return None
def load_csv(name):
    p = find_file(name)
    return pd.read_csv(p) if p else pd.DataFrame()
def load_json(name):
    p = find_file(name)
    return json.load(open(p)) if p else {}
hourly = load_csv('hourly_metrics_gold.csv')
daily = load_csv('daily_metrics_gold.csv')
pred = load_csv('co2_prediction_dashboard_gold.csv')
recommend = load_csv('prescriptive_recommendations_gold.csv')
corr = load_csv('diagnostic_correlation_gold.csv')
outliers = load_csv('diagnostic_hourly_outliers_gold.csv')
summary = load_json('analytics_summary_gold.json')

hdr = '<div class="app-head"><div class="app-title">IoT Air Quality - Gold Node</div>'
hdr += '<div class="app-sub">Monitoring kualitas udara - Brindisi Airport (data historis)</div></div>'
st.markdown(hdr, unsafe_allow_html=True)
page = st.sidebar.radio('Navigasi', ['Ringkasan', 'CO2 & Prediksi', 'Partikulat', 'Kondisi Lingkungan', 'Diagnostik & Rekomendasi', 'Data Explorer'])
st.sidebar.markdown('Pilih halaman untuk melihat ringkasan, prediksi, partikulat, kondisi lingkungan, diagnostik, dan data mentah.')
if hourly.empty:
    st.error('hourly_metrics_gold.csv tidak ditemukan di folder output maupun di samping app.')
    st.stop()
if 'hour_utc' in hourly.columns:
    hourly['hour_utc'] = pd.to_datetime(hourly['hour_utc'], utc=True, errors='coerce')
    hourly = hourly.sort_values('hour_utc')
if 'date_utc' in daily.columns:
    daily['date_utc'] = pd.to_datetime(daily['date_utc'], errors='coerce')
    daily = daily.sort_values('date_utc')
def theme(fig, title=''):
    fig.update_layout(title=title, paper_bgcolor='#111e33', plot_bgcolor='#0d1830', font=dict(color='#c9d6ea', family='Inter'), margin=dict(l=40, r=20, t=55, b=40))
    fig.update_xaxes(gridcolor='rgba(148,178,225,0.15)', color='#93a7c4')
    fig.update_yaxes(gridcolor='rgba(148,178,225,0.15)', color='#93a7c4')
    return fig
def show(fig, title=''):
    st.plotly_chart(theme(fig, title), use_container_width=True)
latest = hourly.tail(1).iloc[0]
def kpi(col, fmt, suffix):
    if col in hourly.columns and pd.notna(latest.get(col)):
        return fmt.format(float(latest[col])) + suffix
    return '-'
total_records = summary.get('curated_unique_rows')
if not total_records and 'sample_count' in hourly.columns:
    total_records = int(hourly['sample_count'].sum())
total_str = '{:,}'.format(int(total_records)) if total_records else '-'
if page == 'Ringkasan':
    st.subheader('Ringkasan')
    cards = st.columns(6)
    cards[0].metric('CO2 terakhir', kpi('co2_mean_ppm', '{:.1f}', ' ppm'))
    cards[1].metric('PM2.5 terakhir', kpi('pm25_mean_ug_m3', '{:.2f}', ' ug/m3'))
    cards[2].metric('PM10 terakhir', kpi('pm10_mean_ug_m3', '{:.2f}', ' ug/m3'))
    cards[3].metric('Suhu terakhir', kpi('temp_mean_c', '{:.1f}', ' C'))
    cards[4].metric('Kelembapan terakhir', kpi('humidity_mean_pct', '{:.1f}', '%'))
    cards[5].metric('Total catatan curated', total_str)
    st.subheader('Tren per jam')
    if 'hour_utc' in hourly.columns:
        opts = [c for c in ['co2_mean_ppm', 'pm25_mean_ug_m3', 'pm10_mean_ug_m3', 'temp_mean_c', 'humidity_mean_pct'] if c in hourly.columns]
        metric = st.selectbox('Pilih parameter', opts)
        show(px.line(hourly, x='hour_utc', y=metric, color_discrete_sequence=['#38bdf8']), 'Tren ' + metric)
    st.subheader('Tren harian')
    if not daily.empty and 'date_utc' in daily.columns:
        if 'co2_mean_ppm' in daily.columns:
            show(px.line(daily, x='date_utc', y='co2_mean_ppm', color_discrete_sequence=['#38bdf8']), 'CO2 rata-rata per hari')
        if 'pm25_mean_ug_m3' in daily.columns:
            show(px.bar(daily, x='date_utc', y='pm25_mean_ug_m3', color_discrete_sequence=['#f59e0b']), 'PM2.5 rata-rata per hari')
    st.subheader('Rata-rata CO2 per bulan')
    if not daily.empty and 'date_utc' in daily.columns and 'co2_mean_ppm' in daily.columns:
        d = daily.copy()
        d['bulan'] = d['date_utc'].dt.to_period('M').astype(str)
        g = d.groupby('bulan', as_index=False)['co2_mean_ppm'].mean()
        show(px.bar(g, x='bulan', y='co2_mean_ppm', color_discrete_sequence=['#38bdf8']), 'Rata-rata CO2 per bulan (ppm)')
elif page == 'CO2 & Prediksi':
    st.subheader('CO2 dan Prediksi 15 Menit')
    pm = summary.get('predictive_metrics') or {}
    if pm:
        c = st.columns(4)
        c[0].metric('MAE model (ppm)', '{:.2f}'.format(float(pm.get('mae_ppm', 0))))
        c[1].metric('RMSE model (ppm)', '{:.2f}'.format(float(pm.get('rmse_ppm', 0))))
        c[2].metric('R2 model', '{:.3f}'.format(float(pm.get('r2', 0))))
        c[3].metric('MAE baseline (ppm)', '{:.2f}'.format(float(pm.get('baseline_persistence_mae_ppm', 0))))
    if not pred.empty and 'timestamp_utc' in pred.columns:
        pred['timestamp_utc'] = pd.to_datetime(pred['timestamp_utc'], utc=True, errors='coerce')
        cols_y = [x for x in ['co2_actual_15m_ppm', 'co2_predicted_15m_ppm'] if x in pred.columns]
        if cols_y:
            show(px.line(pred.tail(1000), x='timestamp_utc', y=cols_y, color_discrete_sequence=['#38bdf8', '#f59e0b']), 'Aktual vs prediksi CO2 15 menit')
    if 'hour_utc' in hourly.columns and 'co2_mean_ppm' in hourly.columns:
        show(px.line(hourly, x='hour_utc', y='co2_mean_ppm', color_discrete_sequence=['#38bdf8']), 'Tren CO2 per jam (ppm)')
elif page == 'Partikulat':
    st.subheader('Partikulat PM2.5 dan PM10')
    if 'hour_utc' in hourly.columns:
        for col in ['pm25_mean_ug_m3', 'pm10_mean_ug_m3']:
            if col in hourly.columns:
                show(px.line(hourly, x='hour_utc', y=col, color_discrete_sequence=['#f59e0b']), 'Tren ' + col)
    st.subheader('Distribusi kategori kualitas udara (PM2.5 harian)')
    if not daily.empty and 'pm25_mean_ug_m3' in daily.columns:
        bins = [-1, 12, 35.4, 55.4, 1000000000]
        labels = ['Baik', 'Sedang', 'Tidak sehat bagi kelompok sensitif', 'Tidak sehat']
        cats = pd.cut(daily['pm25_mean_ug_m3'], bins=bins, labels=labels)
        vc2 = cats.value_counts().rename_axis('kategori').reset_index(name='jumlah_hari')
        cmap = {'Baik': '#34d399', 'Sedang': '#fbbf24', 'Tidak sehat bagi kelompok sensitif': '#fb923c', 'Tidak sehat': '#f87171'}
        show(px.pie(vc2, names='kategori', values='jumlah_hari', hole=0.45, color='kategori', color_discrete_map=cmap), 'Distribusi hari menurut kategori PM2.5')
        st.dataframe(vc2, use_container_width=True)
elif page == 'Kondisi Lingkungan':
    st.subheader('Kondisi Lingkungan: Suhu dan Kelembapan')
    if 'hour_utc' in hourly.columns:
        for col in ['temp_mean_c', 'humidity_mean_pct']:
            if col in hourly.columns:
                show(px.line(hourly, x='hour_utc', y=col, color_discrete_sequence=['#38bdf8']), 'Tren ' + col)
    if not daily.empty and 'date_utc' in daily.columns:
        if 'temp_mean_c' in daily.columns:
            show(px.line(daily, x='date_utc', y='temp_mean_c', color_discrete_sequence=['#f59e0b']), 'Suhu rata-rata per hari')
        if 'humidity_mean_pct' in daily.columns:
            show(px.line(daily, x='date_utc', y='humidity_mean_pct', color_discrete_sequence=['#38bdf8']), 'Kelembapan rata-rata per hari')
elif page == 'Diagnostik & Rekomendasi':
    st.subheader('Heatmap korelasi')
    if not corr.empty and corr.shape[1] > 1:
        c2 = corr.set_index(corr.columns[0])
        fig = px.imshow(c2, text_auto='.2f', color_continuous_scale=['#0d1830', '#1d4ed8', '#38bdf8', '#e0f2fe'], zmin=-1, zmax=1)
        show(fig, 'Korelasi parameter per jam')
    st.subheader('Jumlah outlier per metrik')
    if not outliers.empty and 'metric' in outliers.columns:
        vc = outliers['metric'].value_counts().rename_axis('metric').reset_index(name='jumlah')
        vc = vc.sort_values('jumlah', ascending=True)
        show(px.bar(vc, x='jumlah', y='metric', orientation='h', color_discrete_sequence=['#f59e0b']), 'Jumlah outlier per metrik')
    else:
        st.info('File outlier tidak tersedia di package.')
    st.subheader('Rekomendasi prescriptive')
    if not recommend.empty:
        st.dataframe(recommend, use_container_width=True)
elif page == 'Data Explorer':
    st.subheader('Data Explorer')
    st.write('Data harian')
    if not daily.empty:
        st.dataframe(daily, use_container_width=True)
    st.write('Data per jam')
    if not hourly.empty:
        st.dataframe(hourly, use_container_width=True)
st.caption('Ambang rekomendasi merupakan konfigurasi demonstrasi, bukan standar regulasi. Data historis, bukan live feed.')
