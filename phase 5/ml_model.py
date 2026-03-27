import pickle
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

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

    X = df[FEATURE_COLUMNS]
    y = df["label"]

    stratify_target = y if y.nunique() > 1 else None
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.3,
        random_state=42,
        stratify=stratify_target,
    )

    rf = RandomForestClassifier(
        n_estimators=300,
        random_state=42,
        class_weight="balanced",
        max_depth=None,
        min_samples_split=2,
        min_samples_leaf=1,
    )

    rf.fit(X_train, y_train)
    y_pred = rf.predict(X_test)

    ordered_labels = sorted(LABEL_MAP.keys())
    target_names = [LABEL_MAP[label] for label in ordered_labels]

    print("=== Random Forest Multiclass Results ===")
    print(classification_report(
        y_test,
        y_pred,
        labels=ordered_labels,
        target_names=target_names,
        zero_division=0,
    ))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred, labels=ordered_labels))

    importances = pd.Series(rf.feature_importances_, index=FEATURE_COLUMNS).sort_values(ascending=False)
    print("\nFeature importances:")
    print(importances)

    with open("/home/project/rf_model.pkl", "wb") as f:
        pickle.dump(rf, f)

    print("\nRF multiclass model saved!")
    print(f"Classes learned: {list(rf.classes_)}")


if __name__ == "__main__":
    main()
