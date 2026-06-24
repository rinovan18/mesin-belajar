import time
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify
from prometheus_client import Counter, Gauge, Histogram, generate_latest

# Library utama untuk menarik model asli dari MLflow
import mlflow.pyfunc  

app = Flask(__name__)

# --- 1. DEFINISI METRIK PROMETHEUS ---
REQUEST_COUNT = Counter("app_prediction_requests_total", "Total jumlah request prediksi")
ERROR_COUNT = Counter("app_prediction_errors_total", "Total jumlah request yang menghasilkan error")
PREDICTION_VALUE = Gauge("app_latest_prediction_value", "Nilai hasil prediksi terakhir dari model")
MODEL_LOADED = Gauge("app_model_loaded_status", "Status apakah model berhasil di-load (1 = Sukses, 0 = Gagal)")
REQUEST_LATENCY = Histogram("app_prediction_latency_seconds", "Waktu yang dibutuhkan untuk memproses prediksi")

# --- 2. PROSES MEMUAT MODEL ASLI DARI MLFLOW ---
# Kita set tracking URI ke server MLflow yang berjalan di port 5000
mlflow.set_tracking_uri("http://localhost:5000")
model_uri = "models:/efek-ai/1"

try:
    print(f"Sedang mengunduh dan memuat model dari: {model_uri}...")
    # Memuat model asli (menggantikan fungsi dummy/joblib lokal)
    model = mlflow.pyfunc.load_model(model_uri)
    
    # Jika berhasil dimuat tanpa crash, set status ke 1 (Asli, bukan hardcoded lagi)
    MODEL_LOADED.set(1)
    print("Model MLflow berhasil dimuat! Server siap menerima input.")
except Exception as e:
    MODEL_LOADED.set(0)
    print(f"GAGAL MEMUAT MODEL: {str(e)}")


# --- 3. ENDPOINT PREDIKSI ---
@app.route("/predict", methods=["POST"])
def predict():
    start = time.time()
    try:
        # Mengambil data JSON yang dikirim oleh user
        json_data = request.json
        
        # Mengubah format JSON dataframe_split menjadi Pandas DataFrame asli
        # Ini agar sesuai dengan schema 15 kolom yang diminta oleh model
        df = pd.DataFrame(
            json_data["dataframe_split"]["data"], 
            columns=json_data["dataframe_split"]["columns"]
        )
        
        # PROSES ASLI: Melakukan prediksi menggunakan kecerdasan model buatanmu
        prediction_array = model.predict(df)
        
        # Mengambil angka hasil prediksi (misal baris pertama [0])
        prediction = float(prediction_array[0])
        
        # --- CATAT METRIK KE PROMETHEUS ---
        REQUEST_COUNT.inc()
        PREDICTION_VALUE.set(prediction)  # Nilai yang dikirim ke Grafana sekarang ASLI
        REQUEST_LATENCY.observe(time.time() - start)
        
        return jsonify({"prediction": prediction})
        
    except Exception as e:
        ERROR_COUNT.inc()
        return jsonify({
            "error_code": "BAD_REQUEST",
            "message": "Gagal mengevaluasi model. Pastikan 15 kolom data dikirim dengan lengkap.",
            "stack_trace": str(e)
        }), 400


# --- 4. ENDPOINT METRIKS UNTUK PROMETHEUS ---
@app.route("/metrics", methods=["GET"])
def metrics():
    # Mengembalikan data seluruh metrik di atas dalam format teks standar Prometheus
    return generate_latest(), 200, {"Content-Type": "text/plain; version=0.0.4"}

if __name__ == "__main__":
    # Jalankan exporter di port 5002 (atau sesuaikan dengan docker-compose kamu)
    app.run(host="0.0.0.0", port=5002)