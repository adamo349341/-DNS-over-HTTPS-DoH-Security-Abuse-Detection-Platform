import pandas as pd
import numpy as np
import sys

def extract_features(df):
    df.columns = df.columns.str.strip()

    # Ensure required columns exist
    if "Time" not in df.columns or "Length" not in df.columns:
        raise ValueError("CSV must contain 'Time' and 'Length' columns")

    times = df["Time"].astype(float).values
    sizes = df["Length"].astype(float).values

    # Inter-arrival time
    iat = np.diff(times) if len(times) > 1 else np.array([0])

    features = {
        "mean_size": np.mean(sizes),
        "std_size": np.std(sizes),
        "packet_count": len(sizes),
        "duration": (times[-1] - times[0]) if len(times) > 1 else 0,
        "packets_per_second": len(sizes) / (times[-1] - times[0] + 1e-6),
        "mean_iat": np.mean(iat),
        "std_iat": np.std(iat),
    }

    return features


def anomaly_score(baseline, current):
    diffs = []

    for key in baseline:
        base = baseline[key]
        curr = current[key]

        if base == 0:
            continue

        diff = abs(curr - base) / abs(base)
        diffs.append(diff)

    return np.mean(diffs)


# ---- MAIN ----
if len(sys.argv) < 3:
    print("Usage: python3 fingerprint.py <baseline_csv> <current_csv>")
    sys.exit(1)

baseline_df = pd.read_csv(sys.argv[1])
current_df = pd.read_csv(sys.argv[2])

baseline_features = extract_features(baseline_df)
current_features = extract_features(current_df)

score = anomaly_score(baseline_features, current_features)

print("\n=== Behavioral Fingerprinting ===")

print("\nBaseline:")
for k, v in baseline_features.items():
    print(f"{k}: {v:.4f}")

print("\nCurrent:")
for k, v in current_features.items():
    print(f"{k}: {v:.4f}")

print(f"\nAnomaly score: {score:.4f}")

if score > 0.5:
    print("⚠️ Suspicious behavior detected")
else:
    print("✅ Normal behavior")
