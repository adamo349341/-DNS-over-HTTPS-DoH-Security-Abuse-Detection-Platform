import joblib
import pandas as pd
import numpy as np

LABEL_MAP = {
    0: "🟢 Normal",
    1: "🔴 C2 domains",
    2: "🟠 Homograph domains",
    3: "🟠 Slow drip domains",
    4: "🔴 DGA domains",
    5: "🔴 Tunnel domain",
    6: "🔴 NXDOMAIN flood",
}

FEATURE_COLUMNS = [
    "mean_size",
    "std_size",
    "min_size",
    "max_size",
    "packet_count",
    "mean_iat",
    "std_iat",
    "duration",
    "packets_per_second",
]

model = joblib.load("ml2_model.pkl")

sample = pd.DataFrame([{
    "mean_size": 150.2,
    "std_size": 45.1,
    "min_size": 90,
    "max_size": 280,
    "packet_count": 220,
    "mean_iat": 0.03,
    "std_iat": 0.01,
    "duration": 6.5,
    "packets_per_second": 33.8,
}])[FEATURE_COLUMNS]

pred = int(model.predict(sample)[0])
probs = model.predict_proba(sample)[0]

print("Prediction:", LABEL_MAP[pred])

for cls, prob in zip(model.classes_, probs):
    print(f"{LABEL_MAP[int(cls)]:<24}: {prob*100:.2f}%")
