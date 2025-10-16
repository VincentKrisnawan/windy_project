import requests
import pandas as pd
import time
from datetime import datetime

def fetch_wind_data(lat, lon):
    """
    Mengambil data angin dari Open-Meteo berdasarkan koordinat (latitude, longitude)
    """
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&hourly=windspeed_10m,winddirection_10m,temperature_2m"
    response = requests.get(url)
    
    if response.status_code != 200:
        print(f"⚠️ Gagal ambil data di ({lat}, {lon}) - Status: {response.status_code}")
        return None

    data = response.json()
    df = pd.DataFrame({
        "time": data["hourly"]["time"],
        "wind_speed": data["hourly"]["windspeed_10m"],
        "wind_direction": data["hourly"]["winddirection_10m"],
        "temperature": data["hourly"]["temperature_2m"],
    })
    df["latitude"] = lat
    df["longitude"] = lon
    df["timestamp_fetched"] = datetime.now()
    return df


def generate_indonesia_grid(lat_start=-11, lat_end=6, lon_start=95, lon_end=141, step=2):
    """
    Membuat grid koordinat wilayah Indonesia setiap 'step' derajat
    """
    latitudes = [round(lat, 2) for lat in list(frange(lat_start, lat_end, step))]
    longitudes = [round(lon, 2) for lon in list(frange(lon_start, lon_end, step))]
    coords = [(lat, lon) for lat in latitudes for lon in longitudes]
    return coords


def frange(start, stop, step):
    """
    Mirip range(), tapi mendukung float
    """
    while start <= stop:
        yield start
        start += step


def fetch_all_indonesia():
    """
    Mengambil data angin di seluruh grid Indonesia dan menyimpannya ke CSV
    """
    coords = generate_indonesia_grid()
    print(f"🌏 Jumlah titik grid: {len(coords)} (sekitar seluruh wilayah Indonesia)")
    
    all_data = pd.DataFrame()
    counter = 0

    for lat, lon in coords:
        df = fetch_wind_data(lat, lon)
        if df is not None:
            all_data = pd.concat([all_data, df], ignore_index=True)
        counter += 1
        print(f"✅ Titik {counter}/{len(coords)} selesai: ({lat}, {lon})")
        time.sleep(1)  # jeda 1 detik agar tidak overload API

    # Simpan hasil akhir
    all_data.to_csv("data/data_angin_indonesia.csv", index=False)
    print("\n🎉 Semua data berhasil disimpan di: data/data_angin_indonesia.csv")
    print(f"Total baris data: {len(all_data)}")


if __name__ == "__main__":
    fetch_all_indonesia()
