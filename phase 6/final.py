import pandas as pd
import numpy as np
import joblib
import sys

# ===== LABELS =====
LABEL_MAP = {
    0: "Normal",
    1: "C2 domains",
    2: "Homograph domains",
    3: "Slow drip domains",
    4: "DGA domains",
    5: "Tunnel domain",
    6: "NXDOMAIN flood",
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

# ===== LOAD MODEL =====
model = joblib.load("ml2_model.pkl")

# ===== INPUT FILE =====
if len(sys.argv) < 2:
    print("Usage: final.py <wireshark_csv>")
    sys.exit(1)

csv_file = sys.argv[1]

df = pd.read_csv(csv_file)

# ===== CLEAN COLUMN NAMES =====
df.columns = df.columns.str.strip()

# Expected columns in Wireshark CSV:
# "Time", "Length"
if "Time" not in df.columns or "Length" not in df.columns:
    print("CSV must contain 'Time' and 'Length' columns from Wireshark export")
    sys.exit(1)

# ===== FEATURE EXTRACTION =====

# Packet sizes
sizes = df["Length"].astype(float).values

# Times
times = df["Time"].astype(float).values

# Inter-arrival times
iat = np.diff(times) if len(times) > 1 else np.array([0])

features = {
    "mean_size": np.mean(sizes),
    "std_size": np.std(sizes),
    "min_size": np.min(sizes),
    "max_size": np.max(sizes),
    "packet_count": len(sizes),
    "mean_iat": np.mean(iat),
    "std_iat": np.std(iat),
    "duration": times[-1] - times[0] if len(times) > 1 else 0,
    "packets_per_second": len(sizes) / (times[-1] - times[0] + 1e-6),
}

X = pd.DataFrame([features])[FEATURE_COLUMNS]

# ===== PREDICTION =====
pred = int(model.predict(X)[0])
probs = model.predict_proba(X)[0]

# ===== OUTPUT =====
print("\n=== RESULT ===")
print("Predicted:", LABEL_MAP.get(pred, "Unknown"))

print("\nConfidence:")
for cls, prob in zip(model.classes_, probs):
    print(f"{LABEL_MAP.get(int(cls), str(cls)):<25}: {prob*100:.2f}%")

# ===== DEBUG INFO =====
print("\nExtracted features:")
for k, v in features.items():
    print(f"{k}: {v:.4f}")
