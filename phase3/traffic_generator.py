import dns.resolver
import time
import random

resolver = dns.resolver.Resolver()
resolver.nameservers = ['127.0.0.1']
resolver.port = 53

NORMAL_DOMAINS = [
    "google.com", "youtube.com", "facebook.com",
    "amazon.com", "github.com", "wikipedia.org",
    "netflix.com", "reddit.com", "twitter.com"
]

C2_DOMAINS = [
    "update-windows-service.net",
    "microsoft-update-cdn.com",
    "cdn-content-delivery.xyz",
    "api-sync-service.info",
    "google-analytics-cdn.net"
]

HOMOGRAPH_DOMAINS = [
    "goog1e.com",
    "micros0ft.com",
    "arnazon.com",
    "facebok.com",
    "paypa1.com"
]

SLOW_DRIP_DOMAINS = [
    "a1b2c3.exfil-slow.com",
    "x9y8z7.data-drip.net",
    "q1w2e3.slow-exfil.org"
]

def generate_dga_domain():
    chars = 'abcdefghijklmnopqrstuvwxyz0123456789'
    length = random.randint(10, 20)
    domain = ''.join(random.choices(chars, k=length))
    return f"{domain}.xyz"

def generate_tunnel_domain():
    payload = ''.join(random.choices('abcdefghijklmnop', k=40))
    return f"{payload}.tunnel-test.com"

def generate_nxdomain_flood():
    chars = 'abcdefghijklmnopqrstuvwxyz'
    domain = ''.join(random.choices(chars, k=8))
    return f"{domain}.nonexistent-flood.com"

def query_domain(domain, label):
    try:
        answers = resolver.resolve(domain, 'A')
        print(f"[{label}] {domain} → {answers[0]}")
    except Exception as e:
        print(f"[{label}] {domain} → FAILED")

# Normal traffic
print("=== Generating Normal Traffic ===")
for i in range(20):
    domain = random.choice(NORMAL_DOMAINS)
    query_domain(domain, "NORMAL")
    time.sleep(random.uniform(1, 3))

# DGA
print("\n=== Generating DGA Traffic ===")
for i in range(15):
    query_domain(generate_dga_domain(), "DGA")
    time.sleep(0.5)

# DNS Tunneling
print("\n=== Generating Tunnel Traffic ===")
for i in range(15):
    query_domain(generate_tunnel_domain(), "TUNNEL")
    time.sleep(0.5)

# C2 Beaconing
print("\n=== Generating C2 Beaconing ===")
for i in range(15):
    if i % 3 == 0:
        domain = random.choice(C2_DOMAINS)
        query_domain(domain, "C2")
        time.sleep(2)

# Homograph Attack
print("\n=== Generating Homograph Attack ===")
for i in range(10):
    domain = random.choice(HOMOGRAPH_DOMAINS)
    query_domain(domain, "HOMOGRAPH")
    time.sleep(random.uniform(1, 2))

# Slow Drip
print("\n=== Generating Slow Drip Exfiltration ===")
for i in range(10):
    domain = random.choice(SLOW_DRIP_DOMAINS)
    query_domain(domain, "SLOW_DRIP")
    time.sleep(5)

# NXDOMAIN Flood
print("\n=== Generating NXDOMAIN Flood ===")
for i in range(20):
    query_domain(generate_nxdomain_flood(), "NXFLOOD")
    time.sleep(0.1)

print("\n=== Done ===")
