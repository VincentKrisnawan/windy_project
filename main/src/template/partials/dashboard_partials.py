import streamlit as st
import pandas as pd
import plotly.graph_objects as go

# ======================================================
# ================= SIDEBAR =============================
# ======================================================
def render_sidebar():
    st.sidebar.header("📂 Input Data Cuaca")

    st.sidebar.info(
        "📝 **Syarat Data CSV:**\n"
        "- Kolom wajib: `time`, `wind_speed`, `temperature`\n"
        "- Minimal 48 jam data\n"
        "- Format waktu valid"
    )

    uploaded_file = st.sidebar.file_uploader(
        "Upload File CSV",
        type=["csv"]
    )

    st.sidebar.markdown("---")
    st.sidebar.caption("Contoh header CSV:")
    st.sidebar.code("time,wind_speed,wind_direction,temperature")

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "ℹ️ **Tips Akurasi:**\n"
        "- Data panjang → prediksi stabil\n"
        "- Hindari data kosong\n"
        "- Anomali mempengaruhi hasil"
    )

    return uploaded_file


# ======================================================
# ================= METRIC CARD =========================
# ======================================================
def render_metric_card(prediction_value):

    if prediction_value < 5:
        status = "AMAN"
        color = "#2ecc71"
        icon = "🍃"
        pesan = "Angin tenang, aman untuk aktivitas luar."
    elif prediction_value < 15:
        status = "WASPADA"
        color = "#f39c12"
        icon = "🚩"
        pesan = "Angin cukup kencang, amankan benda ringan."
    else:
        status = "BAHAYA"
        color = "#e74c3c"
        icon = "🌪️"
        pesan = "PERINGATAN: Potensi badai atau angin ekstrem!"

    st.markdown(
        f"""
        <div style="
            border-left: 10px solid {color};
            padding: 25px;
            border-radius: 12px;
            background-color: rgba(255,255,255,0.03);
            margin-bottom: 20px;
        ">
            <h2>{icon} Prediksi Kecepatan Angin</h2>
            <h1 style="margin-bottom:0">{prediction_value:.1f} m/s</h1>
            <h3 style="color:{color}">{status}</h3>
            <p>{pesan}</p>
        </div>
        """,
        unsafe_allow_html=True
    )


# ======================================================
# ================= CHART ===============================
# ======================================================
def render_chart(df_history, prediction_value):

    df_plot = df_history.tail(72).copy()
    last_time = df_plot.index[-1]
    next_time = last_time + pd.Timedelta(hours=1)

    fig = go.Figure()

    fig.add_trace(go.Scatter(
        x=df_plot.index,
        y=df_plot['wind_speed'],
        mode='lines',
        name='Data Historis',
        line=dict(color='#00BFFF', width=2),
        fill='tozeroy',
        fillcolor='rgba(0,191,255,0.1)'
    ))

    fig.add_trace(go.Scatter(
        x=[next_time],
        y=[prediction_value],
        mode='markers+text',
        name='Prediksi AI',
        marker=dict(color='#FF4500', size=18, symbol='star'),
        text=[f"{prediction_value:.1f}"],
        textposition="top center"
    ))

    fig.add_trace(go.Scatter(
        x=[last_time, next_time],
        y=[df_plot['wind_speed'].iloc[-1], prediction_value],
        mode='lines',
        line=dict(color='#FF4500', dash='dot'),
        showlegend=False
    ))

    fig.add_hline(
        y=15,
        line_dash="dash",
        line_color="red",
        annotation_text="Batas Angin Berbahaya (15 m/s)",
        annotation_position="top left"
    )

    fig.update_layout(
        title="📈 Tren Kecepatan Angin & Prediksi 1 Jam Mendatang",
        xaxis_title="Waktu",
        yaxis_title="Kecepatan Angin (m/s)",
        template="plotly_dark",
        hovermode="x unified",
        margin=dict(l=20, r=20, t=60, b=20),
        legend=dict(orientation="h", y=1.1)
    )

    st.plotly_chart(fig, use_container_width=True)