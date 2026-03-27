import pickle
import pandas as pd
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler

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
    "domain_length",
    "subdomain_length",
    "entropy",
    "digit_ratio",
    "vowel_ratio",
    "consonant_ratio",
    "unique_char_ratio",
    "hyphen_count",
    "is_nxdomain",
]


def main() -> None:
    df = pd.read_csv("/home/project/dns_features.csv")

    X = df[FEATURE_COLUMNS].values
    y = df["label"].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    stratify_target = y if len(set(y)) > 1 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X_scaled,
        y,
        test_size=0.3,
        random_state=42,
        stratify=stratify_target,
    )

    model = MLPClassifier(
        hidden_layer_sizes=(128, 64, 32),
        activation="relu",
        solver="adam",
        alpha=0.0005,
        learning_rate_init=0.001,
        max_iter=500,
        random_state=42,
        early_stopping=True,
        validation_fraction=0.1,
    )

    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    ordered_labels = sorted(LABEL_MAP.keys())
    target_names = [LABEL_MAP[label] for label in ordered_labels]

    print("=== Deep Learning Multiclass Results ===")
    print(classification_report(
        y_test,
        y_pred,
        labels=ordered_labels,
        target_names=target_names,
        zero_division=0,
    ))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred, labels=ordered_labels))

    with open("/home/project/dl_model.pkl", "wb") as f:
        pickle.dump(model, f)
    with open("/home/project/scaler.pkl", "wb") as f:
        pickle.dump(scaler, f)

    print("\nDL multiclass model saved!")
    print(f"Classes learned: {list(model.classes_)}")


if __name__ == "__main__":
    main()
