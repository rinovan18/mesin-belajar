import requests
import json
import time

url = "http://localhost:8000/predict"

print("=" * 50)
print("INFERENCE TEST")
print("=" * 50)

for i in range(20):
    payload = {"features": [2.5, 3.1, 1.8, 4.0, 2.2]}
    try:
        response = requests.post(url, json=payload, timeout=5)
        result = response.json()
        print(f"Request {i+1:2d} | Status: {response.status_code} | Prediction: {result}")
    except Exception as e:
        print(f"Request {i+1:2d} | ERROR: {e}")
    time.sleep(0.2)

print("\n✅ Inference test selesai. Cek Prometheus di http://localhost:9090")
print("✅ Cek Grafana di http://localhost:3000")
