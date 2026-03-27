import re
import math
import pandas as pd

LABEL_MAP = {
    0: "Normal",
    1: "C2 domains",
    2: "Homograph domains",
    3: "Slow drip domains",
    4: "DGA domains",
    5: "Tunnel domain",
    6: "NXDOMAIN flood",
}

ATTACK_PATTERNS = {
    1: [
        "c2", "command-control", "beacon", "callback",
        "update-windows", "microsoft-update-cdn",
        "cdn-content-delivery", "api-sync-service",
        "google-analytics-cdn"
    ],
    2: [
        "goog1e", "micros0ft", "arnazon", "facebok", "paypa1"
    ],
    3: [
        "slow-drip", "exfil-slow", "data-drip", "slow-exfil"
    ],
    5: [
        "tunnel", "dns-tunnel", "tunnel-test"
    ],
    6: [
        "nonexistent-flood", "nxdomain", "nx-flood"
    ],
}

VOWELS = set("aeiou")
CONSONANTS = set("bcdfghjklmnpqrstvwxyz")


def entropy(domain: str) -> float:
    if not domain:
        return 0.0
    freq = {}
    for c in domain:
        freq[c] = freq.get(c, 0) + 1
    return -sum((f / len(domain)) * math.log2(f / len(domain)) for f in freq.values())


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


def is_dga_like(domain: str) -> bool:
    name = domain.split(".")[0].lower()

    if len(name) < 8:
        return False

    digits = sum(c.isdigit() for c in name)
    unique_ratio = len(set(name)) / len(name) if name else 0
    vowels = sum(c in VOWELS for c in name if c.isalpha())
    consonants = sum(c in CONSONANTS for c in name if c.isalpha())
    letters = sum(c.isalpha() for c in name)

    vowel_ratio_local = (vowels / letters) if letters else 0
    consonant_ratio_local = (consonants / letters) if letters else 0

    if digits >= 3:
        return True
    if unique_ratio >= 0.75 and len(name) >= 10:
        return True
    if consonant_ratio_local >= 0.8 and len(name) >= 8:
        return True
    if vowel_ratio_local <= 0.2 and len(name) >= 10:
        return True

    return False


def get_label(domain: str) -> int:
    domain = domain.lower()

    for label, indicators in ATTACK_PATTERNS.items():
        if any(indicator in domain for indicator in indicators):
            return label

    if is_dga_like(domain):
        return 4

    return 0


def parse_pihole_log(filepath: str, output_csv: str = "/home/project/dns_features.csv") -> pd.DataFrame:
    records = []
    pattern = re.compile(r"(\w+\s+\d+\s+\d+:\d+:\d+).*query\[A\]\s+(\S+)\s+from")

    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            match = pattern.search(line)
            if not match:
                continue

            timestamp, domain = match.group(1), match.group(2).lower()
            label = get_label(domain)
            subdomain = domain.split(".")[0] if "." in domain else domain

            records.append({
                "timestamp": timestamp,
                "domain": domain,
                "domain_length": len(domain),
                "subdomain_length": len(subdomain),
                "entropy": round(entropy(domain), 4),
                "digit_ratio": round(digit_ratio(domain), 4),
                "vowel_ratio": round(vowel_ratio(domain), 4),
                "consonant_ratio": round(consonant_ratio(domain), 4),
                "unique_char_ratio": round(unique_char_ratio(domain), 4),
                "hyphen_count": hyphen_count(domain),
                "is_nxdomain": 1 if label == 6 else 0,
                "label": label,
                "label_name": LABEL_MAP[label],
            })

    df = pd.DataFrame(records)
    df.to_csv(output_csv, index=False)

    print(f"Extracted {len(df)} records")
    if not df.empty:
        print("\nLabel counts:")
        print(df["label"].value_counts().sort_index())
        print("\nSample rows:")
        print(df.head(20))
    else:
        print("No matching DNS query records were found.")

    return df


if __name__ == "__main__":
    parse_pihole_log("/var/log/pihole/pihole.log")
