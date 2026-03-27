import pandas as pd
import joblib
from sklearn.ensemble import RandomForestClassifier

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

df = pd.read_csv("simple.csv")

X = df[FEATURE_COLUMNS]
y = df["label"]

model = RandomForestClassifier(
    n_estimators=100,
    random_state=42,
    class_weight="balanced"
)

model.fit(X, y)

joblib.dump(model, "ml2_model.pkl")
print("Phase 6 model saved.")
print("Classes learned:", sorted(y.unique()))
