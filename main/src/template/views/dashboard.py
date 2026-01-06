# ===== IMPORT =====
import streamlit as st
import pandas as pd

from models.model import WindPredictor
from src.template.partials.dashboard_partials import (
    render_sidebar,
    render_metric_card,
    render_chart
)

# ===== SETUP PAGE =====
st.set_page_config(
    page_title="Dashboard Prediksi Angin",
    page_icon="🌪️",
    layout="wide"
)

# ===== LOAD MODEL =====
@st.cache_resource
def load_model():
    return WindPredictor()

brain = load_model()

# ===== MAIN FUNCTION =====
def main():

    st.title("🌬️ Dashboard Prediksi Angin Berbasis AI")
    st.caption("Prediksi kecepatan angin 1 jam ke depan")
    st.markdown("---")

    # 1️⃣ INPUT USER
    uploaded_file = render_sidebar()

    if uploaded_file is None:
        st.info("⬅️ Upload CSV di sidebar untuk memulai")
        return

    # 2️⃣ LOAD DATA
    df = pd.read_csv(uploaded_file)

    # 3️⃣ VALIDASI
    required_cols = ['time', 'wind_speed', 'temperature']
    if not all(col in df.columns for col in required_cols):
        st.error(f"❌ Kolom wajib: {required_cols}")
        return

    # 4️⃣ PREPROCESSING
    df['time'] = pd.to_datetime(df['time'])
    df.set_index('time', inplace=True)

    # 5️⃣ RINGKASAN DATA
    st.subheader("📊 Ringkasan Data")
    c1, c2, c3 = st.columns(3)
    c1.metric("Jumlah Data", len(df))
    c2.metric("Angin Maks", f"{df['wind_speed'].max():.1f} m/s")
    c3.metric("Rata-rata", f"{df['wind_speed'].mean():.1f} m/s")

    st.markdown("---")

    # 6️⃣ PREDIKSI
    with st.spinner("🤖 AI memprediksi..."):
        result = brain.predict(df)

    if isinstance(result, tuple):
        st.error(result[1])
        return

    # 7️⃣ TAMPILKAN HASIL
    render_metric_card(result)
    render_chart(df, result)

    # 8️⃣ INSIGHT
    st.subheader("🧠 Insight")
    last = df['wind_speed'].iloc[-1]

    if result > last:
        st.success(f"📈 Angin meningkat {last:.1f} → {result:.1f} m/s")
    else:
        st.info(f"📉 Angin stabil/menurun {last:.1f} → {result:.1f} m/s")


if __name__ == "__main__":
    main()