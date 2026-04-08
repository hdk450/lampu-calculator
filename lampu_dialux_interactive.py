import streamlit as st
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
import math
import pandas as pd

st.set_page_config(page_title="Kalkulator Lampu Pro ala DIALux", layout="wide")

st.title("💡 Simulator Pencahayaan Bangunan Interaktif Pro")
st.markdown("Hitung optimal, pilih jenis ruangan/nama/jenis lampu. Tampilkan jumlah titik lampu & visualisasi!")

# Data standar SNI [web:29][web:31]
jenis_ruangan_data = {
    "Rumah Tinggal": {"Teras": 60, "Ruang Tamu": 150, "Ruang Makan": 200, "Kamar Tidur": 150, "Dapur": 250, "Kamar Mandi": 250},
    "Perkantoran": {"Ruang Direktur": 350, "Ruang Kerja": 350, "Ruang Rapat": 300, "Ruang Komputer": 350},
    "Pendidikan": {"Ruang Kelas": 250, "Perpustakaan": 300, "Laboratorium": 500},
    "Industri": {"Area Produksi Kasar": 200, "Area Produksi Halus": 500, "Produksi Presisi": 1000, "Gudang": 150, "Loading Dock": 500},
    "Kawasan (PJU)": {"Jalan Tol/Arteri": 15, "Jalan Kolektor Sekunder": 10,"Jalan Lokal": 5, "Parkir Luar Ruang": 20, "PJU Tenaga Surya": 12},
    "Lainnya": {"Gudang": 150, "Koridor": 100, "Garasi": 60}
}

# Jenis lampu rekomendasi [web:30]
jenis_lampu_data = {
    "LED Bulb E27": {"lumen": 800, "watt": 8, "cocok": "Umum rumah/kantor"},
    "LED Panel": {"lumen": 3600, "watt": 36, "cocok": "Kantor/ruang kerja"},
    "LED Downlight": {"lumen": 1000, "watt": 10, "cocok": "Dapur/kamar mandi"},
    "LED Tube T8": {"lumen": 1200, "watt": 12, "cocok": "Koridor/gudang"},
    "LED Spotlight": {"lumen": 600, "watt": 6, "cocok": "Aksen"}
}

# Tambah jenis lampu baru
jenis_lampu_data.update({
    "LED High Bay 150W": {"lumen": 20000, "watt": 150, "cocok": "Industri/gudang tinggi plafon"},
    "LED High Bay UFO": {"lumen": 24000, "watt": 200, "cocok": "Produksi luas"},
    "LED Floodlight": {"lumen": 10000, "watt": 100, "cocok": "Loading dock"},
    "PJU LED Solar Street": {"lumen": 8000, "watt": 80, "cocok": "Jalan umum tenaga surya"},
    "PJU LED Cobra Head": {"lumen": 12000, "watt": 120, "cocok": "Jalan arteri/kolektor"}
})

# Sidebar inputs
st.sidebar.header("Detail Ruangan")
kategori = st.sidebar.selectbox("Kategori Ruangan", list(jenis_ruangan_data.keys()))
nama_ruangan = st.sidebar.selectbox("Nama Ruangan", list(jenis_ruangan_data[kategori].keys()))
lux_target = jenis_ruangan_data[kategori][nama_ruangan]
st.sidebar.info(f"Lux Standar SNI: **{lux_target} lux**")

st.sidebar.header("Dimensi Ruangan (Skala Besar)")
panjang = st.sidebar.slider("Panjang (m)", 3.0, 200.0, 20.0, 1.0)  # Max 200m untuk stadion/gudang besar
lebar = st.sidebar.slider("Lebar (m)", 3.0, 150.0, 15.0, 1.0)       # Max 150m
tinggi = st.sidebar.slider("Tinggi (m)", 2.5, 15.0, 4.0, 0.5)       # Max 15m untuk pabrik/gudang tinggi

st.sidebar.header("Jenis Lampu")
tambah_custom = st.sidebar.checkbox("Tambah Lampu Custom")
if tambah_custom:
    custom_nama = st.sidebar.text_input("Nama Lampu", "Custom LED")
    custom_lumen = st.sidebar.number_input("Lumen", 100, 50000, 1000)
    custom_watt = st.sidebar.number_input("Watt", 1, 500, 10)
    jenis_lampu = custom_nama
    lumen_per_lampu = custom_lumen
    watt_per_lampu = custom_watt
    st.sidebar.success(f"{custom_nama}: {custom_lumen} lm, {custom_watt} W")
else:
    jenis_lampu = st.sidebar.selectbox("Pilih dari Daftar", list(jenis_lampu_data.keys()))
    lumen_per_lampu = jenis_lampu_data[jenis_lampu]["lumen"]
    watt_per_lampu = jenis_lampu_data[jenis_lampu]["watt"]

n_lampu_estimate = st.sidebar.slider("Estimasi Awal Lampu", 1, 20, 6)
pos_x_lampu = st.sidebar.slider("Posisi X Utama", 0.0, panjang, panjang/2)

# Perhitungan
luas = panjang * lebar
total_lumen = luas * lux_target
jumlah_lampu_optimal = math.ceil(total_lumen / lumen_per_lampu)
total_watt = jumlah_lampu_optimal * watt_per_lampu

# Simulasi heatmap (menggunakan jumlah optimal)
x = np.linspace(0, panjang, 50)
y = np.linspace(0, lebar, 50)
X, Y = np.meshgrid(x, y)
Z = np.zeros_like(X)
for i in range(jumlah_lampu_optimal):
    lx = np.random.uniform(1, panjang-1) if i > 0 else pos_x_lampu
    ly = np.random.uniform(1, lebar-1)
    dist = np.sqrt((X - lx)**2 + (Y - ly)**2 + 2.5**2)
    Z += lumen_per_lampu / (dist**2 + 1e-6) * 0.01

# Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Luas", f"{luas:.1f} m²")
col2.metric("Lux Target", f"{lux_target}")
col3.metric("Lumen Total", f"{total_lumen:.0f}")
col4.metric("Lampu Optimal", f"{jumlah_lampu_optimal}")

# Heatmap
fig_heatmap = px.imshow(Z, origin='lower', aspect="auto", title=f"Heatmap Iluminasi {nama_ruangan}",
                        labels={'color': 'Lux Approx'})
st.plotly_chart(fig_heatmap, use_container_width=True)

# 3D Plot
fig_3d = go.Figure()
fig_3d.add_trace(go.Surface(z=Z, colorscale='Viridis', showscale=True))
fig_3d.add_trace(go.Scatter3d(x=[pos_x_lampu], y=[lebar/2], z=[tinggi+0.5], mode='markers',
                              marker=dict(size=10, color='yellow'), name='Contoh Posisi'))
fig_3d.update_layout(title="3D Simulasi", scene=dict(aspectmode='data'))
st.plotly_chart(fig_3d, use_container_width=True)

# Di Streamlit
E = st.number_input("Lux Target (SNI)", value=300)
A = panjang * lebar
phi_total = E * A  # LaTeX: st.latex(r"\Phi = E \times A")
N = math.ceil(phi_total / (lumen_per_lampu * 0.7 * 0.75))  # CU=0.7, LLF=0.75
st.latex(r"N = \frac{\Phi}{\phi \times 0.7 \times 0.75}")
st.metric("Jumlah Lampu", N)

# Tombol & Ringkasan
if st.button("🎯 Hitung & Tampilkan Optimal", type="primary"):
    # Di dalam if st.button("🎯 Hitung & Tampilkan Optimal"):
    st.subheader("Ringkasan Desain")
    df_ringkasan = pd.DataFrame({
        "Item": ["Ruangan", "Kategori", "Jenis Lampu", "Jumlah Titik", "Watt Total"],
        "Detail": [nama_ruangan, kategori, jenis_lampu, jumlah_lampu_optimal, f"{total_watt:.0f} W"]
        })
    st.table(df_ringkasan)
    st.balloons()

st.caption("Berdasarkan SNI & standar iluminasi Indonesia.[web:29][web:31][web:30]")