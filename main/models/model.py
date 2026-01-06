import os
import joblib
import pandas as pd
import numpy as np
from tensorflow.keras.models import load_model

class WindPredictor:
    def __init__(self):
        # ==================================================
        # 1. PATH MODEL & SCALER (DINAMIS & AMAN)
        # ==================================================
        current_dir = os.path.dirname(os.path.abspath(__file__))

        model_path = os.path.join(
            current_dir,
            'tools_models',
            'model_angin_bidirectional.h5'
        )

        scaler_path = os.path.join(
            current_dir,
            'tools_models',
            'scaler_angin.pkl'
        )

        print(f"🔄 Memuat model dari: {model_path}")
        print("📁 Model exists:", os.path.exists(model_path))
        print("📁 Scaler exists:", os.path.exists(scaler_path))

        # ==================================================
        # 2. LOAD MODEL (INFERENCE MODE)
        # ==================================================
        try:
            self.model = load_model(model_path, compile=False)
            self.scaler = joblib.load(scaler_path)
            print("✅ Model AI berhasil dimuat!")
        except Exception as e:
            print(f"❌ Error memuat model: {e}")
            raise e

        # ==================================================
        # 3. KONFIGURASI MODEL (HARUS SAMA SAAT TRAINING)
        # ==================================================
        self.look_back = 48
        self.features = [
            'wind_speed', 'wind_direction', 'temperature',
            'hour', 'month', 'wind_lag1', 'wind_lag24', 'wind_rolling'
        ]
        self.target_col = 'wind_speed'

    def _preprocess_input(self, df_raw):
        df = df_raw.copy()

        # pastikan time index
        if 'time' in df.columns:
            df['time'] = pd.to_datetime(df['time'])
            df.set_index('time', inplace=True)

        df.sort_index(inplace=True)

        # feature engineering (HARUS sama dengan training)
        df['hour'] = df.index.hour
        df['month'] = df.index.month
        df['wind_lag1'] = df['wind_speed'].shift(1)
        df['wind_lag24'] = df['wind_speed'].shift(24)
        df['wind_rolling'] = df['wind_speed'].rolling(3).mean()

        df = df.dropna()

        if len(df) < self.look_back:
            raise ValueError("Data kurang dari 48 jam")

        X = df[self.features].tail(self.look_back)
        return X.values


    def predict(self, df_history):
        """
        Dipanggil dari dashboard:
        result = brain.predict(df)
        """
        try:
            # 1. preprocessing
            X = self._preprocess_input(df_history)

            # 2. scaling
            X_scaled = self.scaler.transform(X)

            # 3. reshape untuk LSTM (1, 48, 8)
            X_scaled = X_scaled.reshape(1, self.look_back, len(self.features))

            # 4. prediksi
            pred_scaled = self.model.predict(X_scaled, verbose=0)

            # 5. inverse scaling (khusus wind_speed)
            dummy = np.zeros((1, len(self.features)))
            idx = self.features.index(self.target_col)
            dummy[:, idx] = pred_scaled[0][0]

            result = self.scaler.inverse_transform(dummy)[0, idx]
            return round(float(result), 2)

        except Exception as e:
            print("❌ Predict error:", e)
            return None