# scripts/cleaning_data.py

import pandas as pd
from datetime import datetime

def clean_wind_data(input_path="data/data_angin_indonesia.csv", output_path="data/data_angin_indonesia_clean.csv"):
    print("🚀 Memulai proses pembersihan data...")

    # 1️⃣ Baca file mentah
    df = pd.read_csv(input_path)
    print(f"📄 Data awal: {df.shape[0]} baris, {df.shape[1]} kolom")

    # 2️⃣ Hapus duplikat baris (jika ada)
    df = df.drop_duplicates()
    print(f"✅ Setelah hapus duplikat: {df.shape[0]} baris")

    # 3️⃣ Hapus nilai kosong / NaN
    missing_before = df.isna().sum().sum()
    df = df.dropna()
    missing_after = df.isna().sum().sum()
    print(f"🧩 Nilai kosong dihapus: {missing_before - missing_after}")

    # 4️⃣ Ubah format waktu ke datetime
    if "time" in df.columns:
        df["time"] = pd.to_datetime(df["time"], errors="coerce")

    if "timestamp_fetched" in df.columns:
        df["timestamp_fetched"] = pd.to_datetime(df["timestamp_fetched"], errors="coerce")

    # 5️⃣ Hapus baris dengan waktu tidak valid (NaT)
    df = df.dropna(subset=["time"])

    # 6️⃣ Hapus data tidak logis (outlier):
    # misalnya kecepatan angin negatif atau terlalu besar (>100 m/s)
    if "wind_speed" in df.columns:
        df = df[(df["wind_speed"] >= 0) & (df["wind_speed"] <= 100)]

    # arah angin (0–360 derajat)
    if "wind_direction" in df.columns:
        df = df[(df["wind_direction"] >= 0) & (df["wind_direction"] <= 360)]

    # suhu (temperature): batas wajar di Indonesia (-5 s.d. 45°C)
    if "temperature" in df.columns:
        df = df[(df["temperature"] >= -5) & (df["temperature"] <= 45)]

    print(f"🧮 Setelah pembersihan nilai logis: {df.shape[0]} baris")

    # 7️⃣ Normalisasi kolom angka (pembulatan)
    df["wind_speed"] = df["wind_speed"].round(2)
    df["temperature"] = df["temperature"].round(1)
    df["wind_direction"] = df["wind_direction"].round(0)

    # 8️⃣ Sortir data berdasarkan waktu & lokasi
    df = df.sort_values(by=["time", "latitude", "longitude"]).reset_index(drop=True)

    # 9️⃣ Tambahkan metadata waktu cleaning
    df["cleaned_at"] = datetime.now()

    # 🔟 Simpan hasil bersih ke file baru
    df.to_csv(output_path, index=False)
    print(f"🎉 Data bersih berhasil disimpan di: {output_path}")
    print(f"📊 Total baris akhir: {df.shape[0]}")

if __name__ == "__main__":
    clean_wind_data()