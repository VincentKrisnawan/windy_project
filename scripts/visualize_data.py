# scripts/visualize_data.py

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

# Pastikan folder output tersedia
os.makedirs("output", exist_ok=True)

# === 1️⃣ Baca data bersih === #
df = pd.read_csv("data/data_angin_indonesia_clean.csv")
df["time"] = pd.to_datetime(df["time"])
df = df.dropna(subset=["latitude", "longitude", "wind_speed", "wind_direction"])

# =============================
# GRAFIK 1: Kecepatan Angin per Jam
# =============================
sample_points = df[["latitude", "longitude"]].drop_duplicates().sample(5, random_state=42)

plt.figure(figsize=(10,6))
for _, row in sample_points.iterrows():
    subset = df[(df["latitude"] == row["latitude"]) & (df["longitude"] == row["longitude"])]
    label = f"({row['latitude']}, {row['longitude']})"
    plt.plot(subset["time"], subset["wind_speed"], label=label)

plt.title("Kecepatan Angin per Jam di 5 Titik di Indonesia", fontsize=13, weight='bold')
plt.xlabel("Waktu")
plt.ylabel("Kecepatan Angin (m/s)")
plt.legend(title="Koordinat", fontsize=8)
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig("output/grafik_kecepatan.png", dpi=300)
plt.close()
print("✅ Gambar 1 tersimpan: output/grafik_kecepatan.png")

# =============================
# GRAFIK 2: Distribusi Arah Angin
# =============================
plt.figure(figsize=(8,5))
sns.histplot(df["wind_direction"], bins=36, color="skyblue", kde=True)
plt.title("Distribusi Arah Angin di Seluruh Indonesia", fontsize=13, weight='bold')
plt.xlabel("Arah Angin (derajat 0–360)")
plt.ylabel("Frekuensi")
plt.tight_layout()
plt.savefig("output/distribusi_arah_angin.png", dpi=300)
plt.close()
print("✅ Gambar 2 tersimpan: output/distribusi_arah_angin.png")

# =============================
# GRAFIK 3: Peta Heatmap Kecepatan Angin (Spasial)
# =============================
pivot_df = df.pivot_table(values="wind_speed", index="latitude", columns="longitude", aggfunc="mean")

plt.figure(figsize=(10,7))
sns.heatmap(
    pivot_df,
    cmap="coolwarm",
    cbar_kws={"label": "Kecepatan Angin (m/s)"},
    linewidths=0
)
plt.title("Sebaran Kecepatan Angin di Wilayah Indonesia", fontsize=13, weight='bold')
plt.xlabel("Longitude (Bujur)")
plt.ylabel("Latitude (Lintang)")
plt.tight_layout()
plt.savefig("output/heatmap_angin.png", dpi=300)
plt.close()
print("✅ Gambar 3 tersimpan: output/heatmap_angin.png")
