import csv
import json
import random
from datetime import datetime, timedelta

# --- Configuration ---
NUM_RECORDS = 5_000_000  # Generate 5 million records for a ~500-700MB file
OUTPUT_CSV_FILE = 'synthetic_ipdr_large.csv'
OUTPUT_JSON_FILE = 'synthetic_ipdr_large.json'

# --- Data Pools ---
# Create a pool of IPs to make relationships more likely
ip_pool = [f"192.168.{random.randint(1, 10)}.{random.randint(1, 254)}" for _ in range(200)]
# Add some common public IPs
ip_pool.extend([f"8.8.{random.randint(1, 254)}.{random.randint(1, 254)}" for _ in range(50)])
ip_pool.extend([f"203.0.113.{random.randint(1, 254)}" for _ in range(50)])

def generate_random_ip():
    return random.choice(ip_pool)

def generate_log_entry(start_time):
    a_party_ip = generate_random_ip()
    b_party_ip = generate_random_ip()
    
    # Ensure A and B parties are not the same
    while a_party_ip == b_party_ip:
        b_party_ip = generate_random_ip()

    session_start = start_time + timedelta(seconds=random.randint(1, 3600))
    session_duration = random.randint(5, 300) # Duration in seconds
    
    return {
        "session_id": random.randint(10**9, 10**10 - 1),
        "a_party_ip": a_party_ip,
        "b_party_ip": b_party_ip,
        "a_party_port": random.randint(1024, 65535),
        "b_party_port": random.choice([80, 443, 22, 53]),
        "protocol": "TCP",
        "start_time": session_start.isoformat(),
        "duration_sec": session_duration,
        "bytes_transferred": random.randint(100, 10**7)
    }

# --- Main Generation Logic ---
print("Starting data generation...")
start_time = datetime.now() - timedelta(days=1)

# Generate CSV
print(f"Generating {OUTPUT_CSV_FILE}...")
with open(OUTPUT_CSV_FILE, 'w', newline='') as f:
    fieldnames = ["session_id", "a_party_ip", "b_party_ip", "a_party_port", "b_party_port", "protocol", "start_time", "duration_sec", "bytes_transferred"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    for i in range(NUM_RECORDS):
        writer.writerow(generate_log_entry(start_time))
        if (i + 1) % 500_000 == 0:
            print(f"  ...wrote {i+1}/{NUM_RECORDS} records")

# Generate JSON (line-delimited, good for streaming)
print(f"Generating {OUTPUT_JSON_FILE}...")
with open(OUTPUT_JSON_FILE, 'w') as f:
    for i in range(NUM_RECORDS):
        json.dump(generate_log_entry(start_time), f)
        f.write('\n')
        if (i + 1) % 500_000 == 0:
            print(f"  ...wrote {i+1}/{NUM_RECORDS} records")

print("Generation complete!")