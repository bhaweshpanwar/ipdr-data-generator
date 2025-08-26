import csv
import random
from datetime import datetime, timedelta

# Configuration
NUM_USERS = 20
DAYS_OF_DATA = 100
SESSIONS_PER_USER_PER_DAY = random.randint(5, 20)  # Realistic usage
OUTPUT_FILE = 'test_ipdr_simple.csv'

# Simple data pools
USERS = [
    f"91987654321{i}" for i in range(NUM_USERS)  # Indian MSISDNs
]

PRIVATE_IPS = [
    f"192.168.1.{100 + i}" for i in range(NUM_USERS)  # Each user gets consistent private IP
]

PUBLIC_IPS = [
    "203.0.113.1", "203.0.113.2", "8.8.8.8", "1.1.1.1", 
    "142.250.183.14", "151.101.1.140", "104.16.132.229"
]

COMMON_PORTS = [80, 443, 53, 22, 21, 25, 8080, 3306]

def generate_session(user_idx, base_date):
    # Pick consistent IPs for this user
    subscriber_id = USERS[user_idx]
    src_ip = PRIVATE_IPS[user_idx]
    
    # Random destination
    dst_ip = random.choice(PUBLIC_IPS)
    dst_port = random.choice(COMMON_PORTS)
    
    # Random timing within the day
    session_start = base_date + timedelta(
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59)
    )
    
    # Duration based on service type
    if dst_port in [80, 443, 8080]:  # Web browsing
        duration = random.randint(10, 300)  # 10 seconds to 5 minutes
        bytes_up = random.randint(1000, 50000)
        bytes_down = random.randint(10000, 5000000)  # More download
    elif dst_port == 53:  # DNS
        duration = random.randint(1, 5)
        bytes_up = random.randint(50, 200)
        bytes_down = random.randint(50, 500)
    else:  # Other services
        duration = random.randint(5, 120)
        bytes_up = random.randint(500, 100000)
        bytes_down = random.randint(500, 100000)
    
    end_time = session_start + timedelta(seconds=duration)
    
    return {
        'subscriber_id': subscriber_id,       # Maps to a_party_id
        'start_time': session_start.isoformat(),
        'end_time': end_time.isoformat(),
        'duration_sec': duration,
        'src_ip': src_ip,
        'dst_ip': dst_ip,
        'dst_port': dst_port,
        'protocol': random.choice(['TCP', 'UDP']),
        'bytes_up': bytes_up,
        'bytes_down': bytes_down,
        'nat_ip': random.choice(PUBLIC_IPS[:3]),  # User's public IP
        'nat_port': random.randint(1024, 65535),
        'cell_id': f"CELL_{random.randint(1000, 9999)}",
        'rat_type': random.choice(['4G', '5G', '3G'])
    }

print(f"Generating simple IPDR test data...")
print(f"Users: {NUM_USERS}, Days: {DAYS_OF_DATA}")

# Generate data
all_sessions = []
start_date = datetime.now() - timedelta(days=DAYS_OF_DATA)

for day in range(DAYS_OF_DATA):
    current_date = start_date + timedelta(days=day)
    
    for user_idx in range(NUM_USERS):
        # Each user has random number of sessions per day
        daily_sessions = random.randint(3, 15)
        
        for _ in range(daily_sessions):
            session = generate_session(user_idx, current_date)
            all_sessions.append(session)

# Shuffle sessions to make it realistic
random.shuffle(all_sessions)

# Write CSV
fieldnames = [
    'subscriber_id', 'start_time', 'end_time', 'duration_sec',
    'src_ip', 'dst_ip', 'dst_port', 'protocol', 
    'bytes_up', 'bytes_down', 'nat_ip', 'nat_port',
    'cell_id', 'rat_type'
]

with open(OUTPUT_FILE, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(all_sessions)

print(f"✅ Generated {len(all_sessions)} sessions")
print(f"📄 File: {OUTPUT_FILE}")
print(f"👥 Users: {', '.join(USERS[:5])}{'...' if NUM_USERS > 5 else ''}")
print(f"📊 Average sessions per user: {len(all_sessions) // NUM_USERS}")

# Create a variant with different column names to test AI mapping
variant_file = 'test_ipdr_variant.csv'
variant_mapping = {
    'msisdn': 'subscriber_id',
    'session_start': 'start_time', 
    'session_end': 'end_time',
    'duration_ms': 'duration_sec',  # Will need conversion
    'a_party_ip': 'src_ip',
    'b_party_ip': 'dst_ip', 
    'b_party_port': 'dst_port',
    'l4_protocol': 'protocol',
    'uplink_bytes': 'bytes_up',
    'downlink_bytes': 'bytes_down',
    'public_ip': 'nat_ip',
    'public_port': 'nat_port',
    'tower_id': 'cell_id',
    'network_type': 'rat_type'
}

print(f"\n🔄 Creating variant file with different column names...")
with open(variant_file, 'w', newline='') as f:
    variant_fieldnames = list(variant_mapping.keys())
    writer = csv.DictWriter(f, fieldnames=variant_fieldnames)
    writer.writeheader()
    
    for session in all_sessions:
        variant_row = {}
        for new_name, old_name in variant_mapping.items():
            if old_name == 'duration_sec':
                # Convert to milliseconds for testing
                variant_row[new_name] = session[old_name] * 1000
            else:
                variant_row[new_name] = session[old_name]
        writer.writerow(variant_row)

print(f"📄 Variant file: {variant_file}")
print(f"🤖 This will test your AI mapping with different column names!")
print("\nReady to test! 🚀")