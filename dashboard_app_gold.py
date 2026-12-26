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
.app-head { background: linear-gradient(120deg, #12233f 0%, #0e1a30 70%); border: 1px solid #22375a; border-left: 5px solid #38bdf8; border-radius: 16px; padding: 26px 30px; margin-bottom: 16px; box-shadow: 0 10px 30px rgba(0, 0, 0, 0.35); }
.app-title { font-family: 'Inter', sans-serif; font-size: 30px; font-weight: 800; letter-spacing: 0.5px; color: #ffffff; margin: 0; }
.app-sub { color: #93a7c4; margin-top: 8px; font-size: 15px; line-height: 1.55; }
h2, h3 { font-family: 'Inter', sans-serif; font-weight: 700; color: #e6edf7; }
.kpi-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin: 6px 0 20px 0; }
@media (max-width: 900px) { .kpi-grid { grid-template-columns: repeat(2, 1fr); } }
.kpi-card { background: linear-gradient(150deg, #12233f 0%, #111e33 100%); border: 1px solid #22375a; border-radius: 16px; padding: 18px 20px; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25); }
.kpi-label { font-size: 12px; font-weight: 700; letter-spacing: 0.8px; text-transform: uppercase; color: #7dd3fc; margin-bottom: 6px; }
.kpi-value { font-size: 30px; font-weight: 800; color: #ffffff; line-height: 1.15; white-space: nowrap; }
.kpi-desc { font-size: 13px; color: #93a7c4; line-height: 1.5; margin-top: 8px; }
.info-box { background: #0e1a30; border: 1px solid #22375a; border-left: 4px solid #38bdf8; border-radius: 12px; padding: 14px 18px; margin: 10px 0 18px 0; color: #c9d6ea; font-size: 14px; line-height: 1.65; }
.info-box b { color: #ffffff; }
div[data-testid="stMetric"] { background-color: #111e33; border: 1px solid #22375a; border-radius: 14px; padding: 16px; box-shadow: 0 6px 18px rgba(0, 0, 0, 0.25); }
div[data-testid="stMetric"] label { font-family: 'Inter', sans-serif; font-size: 12px; font-weight: 600; letter-spacing: 0.6px; text-transform: uppercase; color: #93a7c4; }
div[data-testid="stMetric"] div[data-testid="stMetricValue"] { color: #ffffff; font-weight: 700; font-size: 24px; }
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

# Nama ramah + penjelasan untuk setiap parameter sensor.
# Kunci adalah nama kolom asli di data; nilai adalah nama dan arti yang mudah dipahami.
PARAMS = {
    'co2_mean_ppm': {
        'nama': 'CO2 (karbon dioksida)',
        'satuan': 'ppm',
        'arti': 'Rata-rata kadar gas karbon dioksida (CO2) di udara. Satuan ppm = parts per million, artinya jumlah bagian CO2 per sejuta bagian udara. Udara luar yang segar biasanya sekitar 420 ppm; makin tinggi angkanya, makin pekat CO2 di lokasi sensor.',
    },
    'pm25_mean_ug_m3': {
        'nama': 'PM2.5 (partikel debu halus)',
        'satuan': 'µg/m³',
        'arti': 'Rata-rata partikel debu sangat halus berdiameter 2,5 mikrometer atau lebih kecil (sekitar 30 kali lebih tipis dari rambut). Karena sangat kecil, partikel ini bisa masuk jauh ke paru-paru, jadi PM2.5 adalah indikator utama kualitas udara. Satuan µg/m³ = mikrogram per meter kubik udara.',
    },
    'pm10_mean_ug_m3': {
        'nama': 'PM10 (partikel debu kasar)',
        'satuan': 'µg/m³',
        'arti': 'Rata-rata partikel debu berdiameter 10 mikrometer atau lebih kecil, misalnya dari debu jalan dan konstruksi. Lebih besar dari PM2.5, tetapi tetap bisa mengganggu saluran pernapasan. Satuan µg/m³ = mikrogram per meter kubik udara.',
    },
    'temp_mean_c': {
        'nama': 'Suhu udara',
        'satuan': '°C',
        'arti': 'Rata-rata suhu udara di lokasi sensor dalam derajat Celsius (°C).',
    },
    'humidity_mean_pct': {
        'nama': 'Kelembapan udara',
        'satuan': '%',
        'arti': 'Rata-rata kelembapan relatif udara dalam persen (%): seberapa banyak uap air di udara dibanding jumlah maksimum yang bisa ditampung udara pada suhu tersebut. 100% berarti udara jenuh uap air.',
    },
}
def nama_param(col):
    info = PARAMS.get(col)
    return info['nama'] + ' (' + info['satuan'] + ')' if info else col
def arti_param(col):
    info = PARAMS.get(col)
    return info['arti'] if info else ''

hdr = '<div class="app-head"><div class="app-title">IoT Air Quality - Gold Node</div>'
hdr += '<div class="app-sub">Monitoring kualitas udara di Bandara Brindisi (Italia) dari sensor IoT bernama node &quot;Gold&quot; &mdash; nama titik sensornya, bukan emas. Data yang ditampilkan adalah data historis (rekaman masa lalu), bukan siaran langsung.</div></div>'
st.markdown(hdr, unsafe_allow_html=True)
page = st.sidebar.radio('Navigasi', ['Ringkasan', 'CO2 & Prediksi', 'Partikulat', 'Kondisi Lingkungan', 'Diagnostik & Rekomendasi', 'Data Explorer'])
st.sidebar.markdown('Pilih halaman untuk melihat ringkasan, prediksi, partikulat, kondisi lingkungan, diagnostik, dan data mentah.')
with st.sidebar.expander('Panduan istilah'):
    st.markdown(
        '**CO2** = gas karbon dioksida. **ppm** = parts per million (bagian per sejuta).\n\n'
        '**PM2.5 / PM10** = partikel debu halus/kasar di udara; angka 2.5 dan 10 adalah ukuran diameternya dalam mikrometer. **µg/m³** = mikrogram per meter kubik.\n\n'
        '**Curated** = data yang sudah dibersihkan dan lolos pemeriksaan kualitas.\n\n'
        '**MAE / RMSE** = rata-rata besar kesalahan prediksi model (makin kecil makin akurat). **R2** = seberapa baik model menjelaskan data, skala 0-1 (makin mendekati 1 makin baik).\n\n'
        '**Outlier** = data yang nilainya menyimpang jauh dari pola umum. **Korelasi** = seberapa kuat dua parameter bergerak bersama, skala -1 sampai 1.'
    )
if hourly.empty:
    st.error('hourly_metrics_gold.csv tidak ditemukan di folder output maupun di samping app.')
    st.stop()
if 'hour_utc' in hourly.columns:
    hourly['hour_utc'] = pd.to_datetime(hourly['hour_utc'], utc=True, errors='coerce')
    hourly = hourly.sort_values('hour_utc')
if 'date_utc' in daily.columns:
    daily['date_utc'] = pd.to_datetime(daily['date_utc'], errors='coerce')
    daily = daily.sort_values('date_utc')
def theme(fig, title='', x_title='', y_title=''):
    fig.update_layout(title=title, paper_bgcolor='#111e33', plot_bgcolor='#0d1830', font=dict(color='#c9d6ea', family='Inter'), margin=dict(l=40, r=20, t=55, b=40), legend_title_text='')
    fig.update_xaxes(gridcolor='rgba(148,178,225,0.15)', color='#93a7c4', title_text=x_title)
    fig.update_yaxes(gridcolor='rgba(148,178,225,0.15)', color='#93a7c4', title_text=y_title)
    return fig
def show(fig, title='', x_title='', y_title=''):
    st.plotly_chart(theme(fig, title, x_title, y_title), use_container_width=True)
def info_box(teks):
    st.markdown('<div class="info-box">' + teks + '</div>', unsafe_allow_html=True)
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
    st.subheader('Ringkasan kondisi terakhir')
    info_box('Enam kartu di bawah ini adalah <b>nilai rata-rata pada jam terakhir</b> yang terekam sensor, ditambah total data yang sudah dibersihkan. Penjelasan singkat ada di bawah setiap angka.')
    kartu = [
        ('CO2 terakhir', kpi('co2_mean_ppm', '{:.1f}', ' ppm'), 'Kadar gas karbon dioksida. ppm = bagian per sejuta; udara segar sekitar 420 ppm.'),
        ('PM2.5 terakhir', kpi('pm25_mean_ug_m3', '{:.2f}', ' µg/m³'), 'Debu sangat halus (≤2,5 mikrometer) yang bisa masuk ke paru-paru. Indikator utama kualitas udara.'),
        ('PM10 terakhir', kpi('pm10_mean_ug_m3', '{:.2f}', ' µg/m³'), 'Debu kasar (≤10 mikrometer), misalnya debu jalan dan konstruksi.'),
        ('Suhu terakhir', kpi('temp_mean_c', '{:.1f}', ' °C'), 'Suhu udara di lokasi sensor dalam derajat Celsius.'),
        ('Kelembapan terakhir', kpi('humidity_mean_pct', '{:.1f}', '%'), 'Kelembapan relatif: kadar uap air dibanding kapasitas maksimum udara.'),
        ('Total catatan curated', total_str, 'Jumlah baris data sensor yang sudah dibersihkan (curated) dan dipakai analisis.'),
    ]
    html = '<div class="kpi-grid">'
    for label, nilai, desc in kartu:
        html += '<div class="kpi-card"><div class="kpi-label">' + label + '</div><div class="kpi-value">' + nilai + '</div><div class="kpi-desc">' + desc + '</div></div>'
    html += '</div>'
    st.markdown(html, unsafe_allow_html=True)
    st.subheader('Tren per jam')
    info_box('Grafik ini menunjukkan <b>perubahan rata-rata per jam</b> dari parameter yang dipilih, sepanjang periode perekaman. Garis yang terputus atau melompat berarti ada jeda perekaman sensor pada periode itu.')
    if 'hour_utc' in hourly.columns:
        opts = [c for c in ['co2_mean_ppm', 'pm25_mean_ug_m3', 'pm10_mean_ug_m3', 'temp_mean_c', 'humidity_mean_pct'] if c in hourly.columns]
        metric = st.selectbox('Pilih parameter yang ingin dilihat', opts, format_func=nama_param)
        st.caption(arti_param(metric))
        show(px.line(hourly, x='hour_utc', y=metric, color_discrete_sequence=['#38bdf8']),
             'Tren ' + nama_param(metric) + ' per jam', 'Waktu (UTC)', nama_param(metric))
    st.subheader('Tren harian')
    info_box('Dua grafik berikut merangkum data menjadi <b>rata-rata per hari</b>: CO2 di atas dan PM2.5 di bawah, agar pola jangka panjangnya lebih mudah dibaca.')
    if not daily.empty and 'date_utc' in daily.columns:
        if 'co2_mean_ppm' in daily.columns:
            show(px.line(daily, x='date_utc', y='co2_mean_ppm', color_discrete_sequence=['#38bdf8']),
                 'CO2 rata-rata per hari', 'Tanggal (UTC)', 'CO2 (ppm)')
        if 'pm25_mean_ug_m3' in daily.columns:
            show(px.bar(daily, x='date_utc', y='pm25_mean_ug_m3', color_discrete_sequence=['#f59e0b']),
                 'PM2.5 rata-rata per hari', 'Tanggal (UTC)', 'PM2.5 (µg/m³)')
    st.subheader('Rata-rata CO2 per bulan')
    info_box('Setiap batang adalah <b>rata-rata kadar CO2 selama satu bulan</b>, untuk membandingkan antarbulan secara cepat.')
    if not daily.empty and 'date_utc' in daily.columns and 'co2_mean_ppm' in daily.columns:
        d = daily.copy()
        d['bulan'] = d['date_utc'].dt.to_period('M').astype(str)
        g = d.groupby('bulan', as_index=False)['co2_mean_ppm'].mean()
        show(px.bar(g, x='bulan', y='co2_mean_ppm', color_discrete_sequence=['#38bdf8']),
             'Rata-rata CO2 per bulan', 'Bulan', 'CO2 rata-rata (ppm)')
elif page == 'CO2 & Prediksi':
    st.subheader('CO2 dan Prediksi 15 Menit')
    info_box('Halaman ini menilai <b>model machine learning</b> yang memprediksi kadar CO2 <b>15 menit ke depan</b>. '
             '<b>MAE</b> = rata-rata besar kesalahan prediksi; <b>RMSE</b> = mirip MAE tetapi kesalahan besar dihukum lebih berat; '
             '<b>R2</b> = seberapa baik model menjelaskan data (0-1, makin mendekati 1 makin baik); '
             '<b>baseline</b> = tebakan sederhana "nilai berikutnya sama dengan nilai sekarang" sebagai pembanding.')
    pm = summary.get('predictive_metrics') or {}
    if pm:
        c = st.columns(4)
        c[0].metric('MAE model (ppm)', '{:.2f}'.format(float(pm.get('mae_ppm', 0))), help='Rata-rata kesalahan prediksi model. Makin kecil makin akurat.')
        c[1].metric('RMSE model (ppm)', '{:.2f}'.format(float(pm.get('rmse_ppm', 0))), help='Seperti MAE, tetapi kesalahan besar berpengaruh lebih kuat.')
        c[2].metric('R2 model', '{:.3f}'.format(float(pm.get('r2', 0))), help='Skala 0-1. Makin mendekati 1, makin baik model menjelaskan data.')
        c[3].metric('MAE baseline (ppm)', '{:.2f}'.format(float(pm.get('baseline_persistence_mae_ppm', 0))), help='Kesalahan tebakan sederhana tanpa model, sebagai pembanding.')
    if not pred.empty and 'timestamp_utc' in pred.columns:
        pred['timestamp_utc'] = pd.to_datetime(pred['timestamp_utc'], utc=True, errors='coerce')
        cols_y = [x for x in ['co2_actual_15m_ppm', 'co2_predicted_15m_ppm'] if x in pred.columns]
        if cols_y:
            fig = px.line(pred.tail(1000), x='timestamp_utc', y=cols_y, color_discrete_sequence=['#38bdf8', '#f59e0b'])
            nama_seri = {'co2_actual_15m_ppm': 'CO2 aktual', 'co2_predicted_15m_ppm': 'CO2 hasil prediksi'}
            fig.for_each_trace(lambda t: t.update(name=nama_seri.get(t.name, t.name)))
            show(fig, 'CO2 aktual vs hasil prediksi 15 menit', 'Waktu (UTC)', 'CO2 (ppm)')
            st.caption('Garis biru adalah kadar CO2 yang benar-benar terjadi, garis oranye adalah tebakan model 15 menit sebelumnya. Makin rapat kedua garis, makin akurat modelnya.')
    if 'hour_utc' in hourly.columns and 'co2_mean_ppm' in hourly.columns:
        show(px.line(hourly, x='hour_utc', y='co2_mean_ppm', color_discrete_sequence=['#38bdf8']),
             'Tren CO2 per jam', 'Waktu (UTC)', 'CO2 (ppm)')
elif page == 'Partikulat':
    st.subheader('Partikulat PM2.5 dan PM10')
    info_box('<b>Partikulat</b> adalah partikel debu melayang di udara. <b>PM2.5</b> berdiameter 2,5 mikrometer atau lebih kecil sehingga bisa masuk jauh ke paru-paru; '
             '<b>PM10</b> berdiameter 10 mikrometer atau lebih kecil. Keduanya diukur dalam <b>µg/m³</b> (mikrogram per meter kubik udara); makin tinggi, makin kotor udaranya.')
    if 'hour_utc' in hourly.columns:
        for col in ['pm25_mean_ug_m3', 'pm10_mean_ug_m3']:
            if col in hourly.columns:
                show(px.line(hourly, x='hour_utc', y=col, color_discrete_sequence=['#f59e0b']),
                     'Tren ' + nama_param(col) + ' per jam', 'Waktu (UTC)', nama_param(col))
    st.subheader('Distribusi kategori kualitas udara (PM2.5 harian)')
    info_box('Diagram lingkaran ini mengelompokkan <b>setiap hari</b> ke kategori kualitas udara berdasarkan rata-rata PM2.5 hari itu: '
             '<b>Baik</b> (≤12 µg/m³), <b>Sedang</b> (12-35,4), <b>Tidak sehat bagi kelompok sensitif</b> (35,4-55,4; misalnya penderita asma), dan <b>Tidak sehat</b> (di atas 55,4).')
    if not daily.empty and 'pm25_mean_ug_m3' in daily.columns:
        bins = [-1, 12, 35.4, 55.4, 1000000000]
        labels = ['Baik', 'Sedang', 'Tidak sehat bagi kelompok sensitif', 'Tidak sehat']
        cats = pd.cut(daily['pm25_mean_ug_m3'], bins=bins, labels=labels)
        vc2 = cats.value_counts().rename_axis('kategori').reset_index(name='jumlah_hari')
        cmap = {'Baik': '#34d399', 'Sedang': '#fbbf24', 'Tidak sehat bagi kelompok sensitif': '#fb923c', 'Tidak sehat': '#f87171'}
        show(px.pie(vc2, names='kategori', values='jumlah_hari', hole=0.45, color='kategori', color_discrete_map=cmap), 'Distribusi hari menurut kategori PM2.5')
        st.dataframe(vc2.rename(columns={'kategori': 'Kategori kualitas udara', 'jumlah_hari': 'Jumlah hari'}), use_container_width=True)
elif page == 'Kondisi Lingkungan':
    st.subheader('Kondisi Lingkungan: Suhu dan Kelembapan')
    info_box('Selain polusi, sensor juga mencatat <b>suhu udara (°C)</b> dan <b>kelembapan relatif (%)</b>. Keduanya membantu membaca konteks pengukuran polusi, karena suhu dan kelembapan memengaruhi penyebaran partikel di udara.')
    if 'hour_utc' in hourly.columns:
        for col in ['temp_mean_c', 'humidity_mean_pct']:
            if col in hourly.columns:
                show(px.line(hourly, x='hour_utc', y=col, color_discrete_sequence=['#38bdf8']),
                     'Tren ' + nama_param(col) + ' per jam', 'Waktu (UTC)', nama_param(col))
    if not daily.empty and 'date_utc' in daily.columns:
        if 'temp_mean_c' in daily.columns:
            show(px.line(daily, x='date_utc', y='temp_mean_c', color_discrete_sequence=['#f59e0b']),
                 'Suhu rata-rata per hari', 'Tanggal (UTC)', 'Suhu (°C)')
        if 'humidity_mean_pct' in daily.columns:
            show(px.line(daily, x='date_utc', y='humidity_mean_pct', color_discrete_sequence=['#38bdf8']),
                 'Kelembapan rata-rata per hari', 'Tanggal (UTC)', 'Kelembapan (%)')
elif page == 'Diagnostik & Rekomendasi':
    st.subheader('Heatmap korelasi')
    info_box('<b>Korelasi</b> mengukur seberapa kuat dua parameter bergerak bersama, dari <b>-1 sampai 1</b>: mendekati 1 berarti keduanya naik-turun bersama, '
             'mendekati -1 berarti berlawanan arah, dan mendekati 0 berarti hampir tidak berhubungan. Warna makin terang berarti hubungan makin kuat positif.')
    if not corr.empty and corr.shape[1] > 1:
        c2 = corr.set_index(corr.columns[0])
        c2.index = [nama_param(str(i)) for i in c2.index]
        c2.columns = [nama_param(str(c)) for c in c2.columns]
        fig = px.imshow(c2, text_auto='.2f', color_continuous_scale=['#0d1830', '#1d4ed8', '#38bdf8', '#e0f2fe'], zmin=-1, zmax=1)
        show(fig, 'Korelasi antarparameter per jam')
    st.subheader('Jumlah outlier per metrik')
    info_box('<b>Outlier</b> adalah data yang nilainya menyimpang jauh dari pola umum, misalnya lonjakan sesaat atau gangguan sensor. Grafik ini menghitung berapa banyak outlier ditemukan pada tiap parameter selama pemeriksaan kualitas data.')
    if not outliers.empty and 'metric' in outliers.columns:
        vc = outliers['metric'].value_counts().rename_axis('metric').reset_index(name='jumlah')
        vc['metric'] = vc['metric'].astype(str).map(lambda m: nama_param(m))
        vc = vc.sort_values('jumlah', ascending=True)
        show(px.bar(vc, x='jumlah', y='metric', orientation='h', color_discrete_sequence=['#f59e0b']),
             'Jumlah outlier per parameter', 'Jumlah outlier', 'Parameter')
    else:
        st.info('File outlier tidak tersedia di package.')
    st.subheader('Rekomendasi prescriptive')
    info_box('<b>Rekomendasi prescriptive</b> adalah saran tindakan otomatis yang dihasilkan sistem berdasarkan ambang batas yang dikonfigurasi, misalnya anjuran ventilasi saat CO2 tinggi. Ambangnya adalah konfigurasi demonstrasi, bukan standar regulasi resmi.')
    if not recommend.empty:
        st.dataframe(recommend, use_container_width=True)
elif page == 'Data Explorer':
    st.subheader('Data Explorer')
    info_box('Halaman ini menampilkan <b>tabel data mentah hasil olahan</b> apa adanya, untuk diperiksa atau diunduh. Nama kolomnya masih nama teknis dari pipeline data; arti parameter utamanya ada di Panduan istilah pada menu samping.')
    st.write('Data harian (satu baris = rata-rata satu hari)')
    if not daily.empty:
        st.dataframe(daily, use_container_width=True)
    st.write('Data per jam (satu baris = rata-rata satu jam)')
    if not hourly.empty:
        st.dataframe(hourly, use_container_width=True)
st.caption('Ambang rekomendasi merupakan konfigurasi demonstrasi, bukan standar regulasi. Data historis, bukan live feed.')
