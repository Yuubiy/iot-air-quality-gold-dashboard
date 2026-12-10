from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st
st.set_page_config(page_title='IoT Air Quality - Gold Node', layout='wide')
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Press+Start+2P&display=swap');
.stApp { background-color: #14290d; color: #f2ecd8; }
section[data-testid="stSidebar"] { background-color: #4a2f18; border-right: 4px solid #2e1c0a; }
section[data-testid="stSidebar"] * { color: #f2ecd8; }
div[role="radiogroup"] label { background: linear-gradient(#8f8f8f, #6e6e6e); border: 3px solid; border-color: #d8d8d8 #2b2b2b #2b2b2b #d8d8d8; border-radius: 0px; padding: 10px 12px; margin-bottom: 8px; }
div[role="radiogroup"] label:hover { background: linear-gradient(#8ee88e, #55b855); }
div[role="radiogroup"] label:has(input:checked) { background: linear-gradient(#a5f2a5, #5fd35f); }
div[role="radiogroup"] label p { font-family: 'Press Start 2P', monospace; font-size: 10px; color: #ffffff; text-shadow: 2px 2px 0 #383838; }
div[role="radiogroup"] label:has(input:checked) p { color: #10240a; text-shadow: none; }
div[role="radiogroup"] label > div:first-child { display: none; }
.grass-head { background: linear-gradient(to bottom, #5da33a 0%, #5da33a 36%, #7a4a21 36%, #7a4a21 100%); border: 4px solid; border-color: #b08348 #2e1c0a #2e1c0a #b08348; border-radius: 0px; padding: 22px 26px; margin-bottom: 18px; }
.grass-title { font-family: 'Press Start 2P', monospace; font-size: 26px; color: #ffffff; text-shadow: 3px 3px 0 #2b2b2b; margin: 0; }
.grass-sub { color: #ffe9a8; margin-top: 10px; font-size: 15px; text-shadow: 1px 1px 0 #2b2b2b; }
h2, h3 { font-family: 'Press Start 2P', monospace; color: #8ee88e; font-size: 16px; text-shadow: 2px 2px 0 #10240a; }
div[data-testid="stMetric"] { background-color: #6b4423; border: 4px solid; border-color: #b08348 #2e1c0a #2e1c0a #b08348; border-radius: 0px; padding: 14px; }
div[data-testid="stMetric"] label { font-family: 'Press Start 2P', monospace; font-size: 10px; color: #ffe9a8; }
div[data-testid="stMetric"] div[data-testid="stMetricValue"] { color: #a5f2a5; font-weight: 700; }
div[data-testid="stMetricValue"] { font-size: 24px; }
.stDataFrame { border: 4px solid; border-color: #b08348 #2e1c0a #2e1c0a #b08348; border-radius: 0px; }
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

hdr = '<div class="grass-head"><div class="grass-title">IOT AIR QUALITY - GOLD NODE</div>'
hdr += '<div class="grass-sub">Monitoring kualitas udara - Brindisi Airport (data historis)</div></div>'
st.markdown(hdr, unsafe_allow_html=True)
page = st.sidebar.radio('Navigasi', ['Ringkasan', 'CO2 & Prediksi', 'Partikulat', 'Kondisi Lingkungan', 'Diagnostik & Rekomendasi', 'Data Explorer'])
st.sidebar.markdown('Panel navigasi gaya inventory Minecraft: pilih halaman lewat tombol batu di atas.')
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
    fig.update_layout(title=title, paper_bgcolor='#5b3a1e', plot_bgcolor='#3d2812', font=dict(color='#f7ecd2'), margin=dict(l=40, r=20, t=55, b=40))
    fig.update_xaxes(gridcolor='rgba(0,0,0,0.45)', color='#f7ecd2')
    fig.update_yaxes(gridcolor='rgba(0,0,0,0.45)', color='#f7ecd2')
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
        show(px.line(hourly, x='hour_utc', y=metric, color_discrete_sequence=['#63e06a']), 'Tren ' + metric)
    st.subheader('Tren harian')
    if not daily.empty and 'date_utc' in daily.columns:
        if 'co2_mean_ppm' in daily.columns:
            show(px.line(daily, x='date_utc', y='co2_mean_ppm', color_discrete_sequence=['#63e06a']), 'CO2 rata-rata per hari')
        if 'pm25_mean_ug_m3' in daily.columns:
            show(px.bar(daily, x='date_utc', y='pm25_mean_ug_m3', color_discrete_sequence=['#f2c94c']), 'PM2.5 rata-rata per hari')
    st.subheader('Rata-rata CO2 per bulan')
    if not daily.empty and 'date_utc' in daily.columns and 'co2_mean_ppm' in daily.columns:
        d = daily.copy()
        d['bulan'] = d['date_utc'].dt.to_period('M').astype(str)
        g = d.groupby('bulan', as_index=False)['co2_mean_ppm'].mean()
        show(px.bar(g, x='bulan', y='co2_mean_ppm', color_discrete_sequence=['#63e06a']), 'Rata-rata CO2 per bulan (ppm)')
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
            show(px.line(pred.tail(1000), x='timestamp_utc', y=cols_y, color_discrete_sequence=['#63e06a', '#f2c94c']), 'Aktual vs prediksi CO2 15 menit')
    if 'hour_utc' in hourly.columns and 'co2_mean_ppm' in hourly.columns:
        show(px.line(hourly, x='hour_utc', y='co2_mean_ppm', color_discrete_sequence=['#63e06a']), 'Tren CO2 per jam (ppm)')
elif page == 'Partikulat':
    st.subheader('Partikulat PM2.5 dan PM10')
    if 'hour_utc' in hourly.columns:
        for col in ['pm25_mean_ug_m3', 'pm10_mean_ug_m3']:
            if col in hourly.columns:
                show(px.line(hourly, x='hour_utc', y=col, color_discrete_sequence=['#f2c94c']), 'Tren ' + col)
    st.subheader('Distribusi kategori kualitas udara (PM2.5 harian)')
    if not daily.empty and 'pm25_mean_ug_m3' in daily.columns:
        bins = [-1, 12, 35.4, 55.4, 1000000000]
        labels = ['Baik', 'Sedang', 'Tidak sehat bagi kelompok sensitif', 'Tidak sehat']
        cats = pd.cut(daily['pm25_mean_ug_m3'], bins=bins, labels=labels)
        vc2 = cats.value_counts().rename_axis('kategori').reset_index(name='jumlah_hari')
        cmap = {'Baik': '#63e06a', 'Sedang': '#f2c94c', 'Tidak sehat bagi kelompok sensitif': '#e08a3c', 'Tidak sehat': '#c0392b'}
        show(px.pie(vc2, names='kategori', values='jumlah_hari', hole=0.45, color='kategori', color_discrete_map=cmap), 'Distribusi hari menurut kategori PM2.5')
        st.dataframe(vc2, use_container_width=True)
elif page == 'Kondisi Lingkungan':
    st.subheader('Kondisi Lingkungan: Suhu dan Kelembapan')
    if 'hour_utc' in hourly.columns:
        for col in ['temp_mean_c', 'humidity_mean_pct']:
            if col in hourly.columns:
                show(px.line(hourly, x='hour_utc', y=col, color_discrete_sequence=['#63e06a']), 'Tren ' + col)
    if not daily.empty and 'date_utc' in daily.columns:
        if 'temp_mean_c' in daily.columns:
            show(px.line(daily, x='date_utc', y='temp_mean_c', color_discrete_sequence=['#f2c94c']), 'Suhu rata-rata per hari')
        if 'humidity_mean_pct' in daily.columns:
            show(px.line(daily, x='date_utc', y='humidity_mean_pct', color_discrete_sequence=['#63e06a']), 'Kelembapan rata-rata per hari')
elif page == 'Diagnostik & Rekomendasi':
    st.subheader('Heatmap korelasi')
    if not corr.empty and corr.shape[1] > 1:
        c2 = corr.set_index(corr.columns[0])
        fig = px.imshow(c2, text_auto='.2f', color_continuous_scale=['#3d2812', '#7a4a21', '#63e06a', '#d8ffd8'], zmin=-1, zmax=1)
        show(fig, 'Korelasi parameter per jam')
    st.subheader('Jumlah outlier per metrik')
    if not outliers.empty and 'metric' in outliers.columns:
        vc = outliers['metric'].value_counts().rename_axis('metric').reset_index(name='jumlah')
        vc = vc.sort_values('jumlah', ascending=True)
        show(px.bar(vc, x='jumlah', y='metric', orientation='h', color_discrete_sequence=['#f2c94c']), 'Jumlah outlier per metrik')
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
