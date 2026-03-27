import math
import pickle
import numpy as np
import pandas as pd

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

VOWELS = set("aeiou")
CONSONANTS = set("bcdfghjklmnpqrstvwxyz")

print("Loading models...")

with open("/home/project/rf_model.pkl", "rb") as f:
    rf_model = pickle.load(f)

with open("/home/project/dl_model.pkl", "rb") as f:
    dl_model = pickle.load(f)

with open("/home/project/scaler.pkl", "rb") as f:
    scaler = pickle.load(f)

print("✅ Models loaded!\n")


def entropy(text: str) -> float:
    if not text:
        return 0.0
    freq = {}
    for c in text:
        freq[c] = freq.get(c, 0) + 1
    return -sum((f / len(text)) * math.log2(f / len(text)) for f in freq.values())


def digit_ratio(text: str) -> float:
    if not text:
        return 0.0
    return sum(c.isdigit() for c in text) / len(text)


def vowel_ratio(text: str) -> float:
    letters = [c.lower() for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(c in VOWELS for c in letters) / len(letters)


def consonant_ratio(text: str) -> float:
    letters = [c.lower() for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(c in CONSONANTS for c in letters) / len(letters)


def unique_char_ratio(text: str) -> float:
    if not text:
        return 0.0
    return len(set(text)) / len(text)


def hyphen_count(text: str) -> int:
    return text.count("-")


def extract_features(domain: str) -> dict:
    lowered = domain.strip().lower()
    subdomain = lowered.split(".")[0] if "." in lowered else lowered

    is_nxdomain = 1 if any(
        token in lowered for token in ["nxdomain", "nonexistent-flood", "nx-flood"]
    ) else 0

    return {
        "domain_length": len(lowered),
        "subdomain_length": len(subdomain),
        "entropy": round(entropy(lowered), 4),
        "digit_ratio": round(digit_ratio(lowered), 4),
        "vowel_ratio": round(vowel_ratio(lowered), 4),
        "consonant_ratio": round(consonant_ratio(lowered), 4),
        "unique_char_ratio": round(unique_char_ratio(lowered), 4),
        "hyphen_count": hyphen_count(lowered),
        "is_nxdomain": is_nxdomain,
    }


def get_top_prediction(probabilities: np.ndarray, classes: np.ndarray):
    top_idx = int(np.argmax(probabilities))
    predicted_class = int(classes[top_idx])
    confidence = float(probabilities[top_idx]) * 100
    return predicted_class, confidence


def print_probability_breakdown(model_name: str, probabilities: np.ndarray, classes: np.ndarray) -> None:
    print(f"\n{model_name} probabilities:")
    ranked = sorted(zip(classes, probabilities), key=lambda x: x[1], reverse=True)
    for class_id, prob in ranked:
        print(f"  {LABEL_MAP[int(class_id)]:<24} : {prob * 100:6.2f}%")


def predict_domain(domain: str) -> None:
    features = extract_features(domain)

    X_df = pd.DataFrame([[features[col] for col in FEATURE_COLUMNS]], columns=FEATURE_COLUMNS)

    rf_pred = int(rf_model.predict(X_df)[0])
    rf_probs = rf_model.predict_proba(X_df)[0]
    rf_class, rf_conf = get_top_prediction(rf_probs, rf_model.classes_)

    X_scaled = scaler.transform(X_df)
    dl_pred = int(dl_model.predict(X_scaled)[0])
    dl_probs = dl_model.predict_proba(X_scaled)[0]
    dl_class, dl_conf = get_top_prediction(dl_probs, dl_model.classes_)

    print(f"\n{'=' * 60}")
    print(f"Domain        : {domain}")
    print(f"{'=' * 60}")
    print("Features:")
    for col in FEATURE_COLUMNS:
        print(f"  {col:<17}: {features[col]}")

    print(f"\nRandom Forest  : {LABEL_MAP[rf_pred]} ({rf_conf:.1f}% confidence)")
    print(f"Deep Learning  : {LABEL_MAP[dl_pred]} ({dl_conf:.1f}% confidence)")

    print_probability_breakdown("Random Forest", rf_probs, rf_model.classes_)
    print_probability_breakdown("Deep Learning", dl_probs, dl_model.classes_)

    if rf_pred == dl_pred:
        print(f"\n✅ Both models agree: {LABEL_MAP[rf_pred]}")
    else:
        print("\n⚠️ Models disagree: manual review recommended")
        print(f"   RF predicted: {LABEL_MAP[rf_class]}")
        print(f"   DL predicted: {LABEL_MAP[dl_class]}")


print("🚀 DNS Threat Detection System - Multiclass Version")
print("Type a domain to analyze, or 'quit' to exit\n")

while True:
    domain = input("Enter domain: ").strip().lower()
    if domain == "quit":
        print("Goodbye!")
        break
    if not domain:
        continue
    predict_domain(domain)
