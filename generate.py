import csv
import json
import random
import string
import ipaddress
from datetime import datetime, timedelta
from faker import Faker

# Initialize Faker for realistic data
fake = Faker()

# --- Configuration ---
NUM_RECORDS = 5_000_000  # Generate 5 million records
OUTPUT_CSV_FILE = 'synthetic_ipdr_comprehensive.csv'
OUTPUT_JSON_FILE = 'synthetic_ipdr_comprehensive.json'

# --- Enhanced Data Pools ---

# Realistic MSISDN pool (Indian mobile numbers)
COUNTRY_CODES = ['91', '1', '44', '49', '33', '86']  # India, US, UK, Germany, France, China
OPERATOR_CODES = {
    '91': ['98765', '99999', '90123', '88888', '77777'],  # Indian operators
    '1': ['555', '212', '310', '415'],  # US area codes  
    '44': ['7911', '7700', '7400'],  # UK mobile
}

def generate_msisdn():
    country = random.choice(COUNTRY_CODES)
    if country in OPERATOR_CODES:
        operator = random.choice(OPERATOR_CODES[country])
        remaining_digits = 15 - len(country) - len(operator)
        suffix = ''.join([str(random.randint(0, 9)) for _ in range(remaining_digits)])
        return f"{country}{operator}{suffix}"
    else:
        # Generate generic international number
        return f"{country}{''.join([str(random.randint(0, 9)) for _ in range(10)])}"

# IMSI pool (15 digits: MCC + MNC + MSIN)
def generate_imsi():
    mcc = random.choice(['404', '405', '310', '262', '208'])  # India, US, Germany, France
    mnc = f"{random.randint(10, 99):02d}"
    msin = ''.join([str(random.randint(0, 9)) for _ in range(10)])
    return f"{mcc}{mnc}{msin}"

# IMEI pool (15 digits)
def generate_imei():
    tac = random.choice(['35', '86', '01'])  # Type Allocation Codes
    manufacturer = ''.join([str(random.randint(0, 9)) for _ in range(6)])
    serial = ''.join([str(random.randint(0, 9)) for _ in range(6)])
    return f"{tac}{manufacturer}{serial}"

# Create realistic IP pools
PRIVATE_IP_RANGES = [
    "192.168.0.0/16",
    "10.0.0.0/8", 
    "172.16.0.0/12"
]

PUBLIC_IP_RANGES = [
    "8.8.8.0/24",      # Google DNS
    "1.1.1.0/24",      # Cloudflare
    "203.0.113.0/24",  # Test range
    "198.51.100.0/24", # Test range
    "151.101.0.0/16",  # Reddit/Fastly
    "104.16.0.0/12"    # Cloudflare
]

def generate_ip_from_range(cidr_range):
    network = ipaddress.IPv4Network(cidr_range)
    return str(random.choice(list(network.hosts())))

def generate_private_ip():
    range_choice = random.choice(PRIVATE_IP_RANGES)
    return generate_ip_from_range(range_choice)

def generate_public_ip():
    range_choice = random.choice(PUBLIC_IP_RANGES)
    return generate_ip_from_range(range_choice)

# Cell ID patterns
CELL_ID_PATTERNS = [
    lambda: f"CELL_{random.randint(10000, 99999)}_SECTOR_{random.choice(['A', 'B', 'C'])}",
    lambda: f"{random.randint(400, 450)}-{random.randint(10, 99)}-{random.randint(1000, 9999)}",
    lambda: f"eNB_{random.randint(1000, 9999)}_{random.randint(1, 3)}"
]

# Service patterns based on destination ports
SERVICE_PATTERNS = {
    80: {'service': 'HTTP/WEB', 'bytes_range': (1000, 5000000), 'duration_range': (5, 300)},
    443: {'service': 'HTTPS/WEB', 'bytes_range': (2000, 8000000), 'duration_range': (10, 600)},
    53: {'service': 'DNS', 'bytes_range': (50, 500), 'duration_range': (1, 5)},
    22: {'service': 'SSH', 'bytes_range': (100, 10000), 'duration_range': (60, 3600)},
    21: {'service': 'FTP', 'bytes_range': (1000, 50000000), 'duration_range': (30, 1800)},
    25: {'service': 'SMTP', 'bytes_range': (500, 5000), 'duration_range': (5, 30)},
    993: {'service': 'IMAPS', 'bytes_range': (1000, 20000), 'duration_range': (10, 300)},
    8080: {'service': 'HTTP-ALT', 'bytes_range': (1000, 3000000), 'duration_range': (5, 180)},
    3306: {'service': 'MySQL', 'bytes_range': (200, 50000), 'duration_range': (1, 60)},
    6379: {'service': 'Redis', 'bytes_range': (100, 10000), 'duration_range': (1, 10)}
}

def generate_comprehensive_log_entry(base_time, user_pool):
    # Pick a consistent user from pool (creates realistic user patterns)
    user_info = random.choice(user_pool)
    
    # Choose service type to influence other fields
    dst_port = random.choice(list(SERVICE_PATTERNS.keys()))
    service_info = SERVICE_PATTERNS[dst_port]
    
    # Generate realistic session timing
    session_start = base_time + timedelta(
        days=random.randint(0, 7),
        hours=random.randint(0, 23),
        minutes=random.randint(0, 59),
        seconds=random.randint(0, 59)
    )
    
    duration_seconds = random.randint(*service_info['duration_range'])
    session_end = session_start + timedelta(seconds=duration_seconds)
    
    # Generate realistic data volumes based on service
    total_bytes = random.randint(*service_info['bytes_range'])
    
    # Realistic up/down ratio based on service type
    if dst_port in [80, 443, 8080]:  # Web traffic - mostly download
        bytes_up = random.randint(int(total_bytes * 0.05), int(total_bytes * 0.2))
        bytes_down = total_bytes - bytes_up
    elif dst_port == 21:  # FTP - could be upload or download
        if random.random() > 0.5:  # Upload scenario
            bytes_up = random.randint(int(total_bytes * 0.7), total_bytes)
            bytes_down = total_bytes - bytes_up
        else:  # Download scenario
            bytes_down = random.randint(int(total_bytes * 0.7), total_bytes)
            bytes_up = total_bytes - bytes_down
    else:  # Other services - more balanced
        bytes_up = random.randint(int(total_bytes * 0.3), int(total_bytes * 0.7))
        bytes_down = total_bytes - bytes_up
    
    # Generate network details
    src_ip = user_info['private_ip']
    nat_ip = generate_public_ip()  # User's public IP after NAT
    dst_ip = generate_public_ip()  # Destination server
    
    # Protocol selection
    protocol = random.choices(
        ['TCP', 'UDP', 'ICMP'], 
        weights=[85, 12, 3]  # TCP is most common
    )[0]
    
    # RAT type selection (realistic distribution)
    rat_type = random.choices(
        ['4G', '5G', '3G', '2G'],
        weights=[60, 25, 10, 5]
    )[0]
    
    return {
        # === SUBSCRIBER IDENTIFICATION ===
        "subscriber_id": user_info['msisdn'],  # This should map to a_party_id
        "msisdn": user_info['msisdn'],
        "imsi": user_info['imsi'],
        "imei": user_info['imei'],
        
        # === SESSION DETAILS ===
        "session_id": f"SID_{random.randint(10**12, 10**13-1)}",
        "charging_id": random.randint(10**8, 10**9-1),
        
        # === TIMING ===
        "start_time": session_start.isoformat(),
        "end_time": session_end.isoformat(),
        "duration_sec": duration_seconds,
        "duration_ms": duration_seconds * 1000,
        
        # === NETWORK DETAILS ===
        "a_party_ip": src_ip,           # Maps to src_ip
        "private_ip": src_ip,           # Alternative naming
        "source_ip": src_ip,            # Another alternative
        "a_party_port": random.randint(1024, 65535),
        "source_port": random.randint(1024, 65535),
        
        "public_ip": nat_ip,            # Maps to nat_ip
        "nat_ip": nat_ip,
        "external_ip": nat_ip,
        "nat_port": random.randint(1024, 65535),
        
        "b_party_ip": dst_ip,           # Maps to dst_ip
        "destination_ip": dst_ip,       # Alternative naming
        "server_ip": dst_ip,            # Another alternative
        "b_party_port": dst_port,       # Maps to dst_port
        "destination_port": dst_port,
        "server_port": dst_port,
        
        # === PROTOCOL & SERVICE ===
        "protocol": protocol,
        "l4_protocol": protocol,
        "transport_protocol": protocol,
        "service_type": service_info['service'],
        "application_protocol": "HTTP" if dst_port in [80, 8080] else "HTTPS" if dst_port == 443 else "OTHER",
        
        # === DATA VOLUMES ===
        "bytes_up": bytes_up,
        "uplink_volume": bytes_up,
        "upload_bytes": bytes_up,
        "tx_bytes": bytes_up,
        "sent_bytes": bytes_up,
        
        "bytes_down": bytes_down, 
        "downlink_volume": bytes_down,
        "download_bytes": bytes_down,
        "rx_bytes": bytes_down,
        "received_bytes": bytes_down,
        "bytes_transferred": total_bytes,  # Total volume
        
        # === RADIO ACCESS NETWORK ===
        "cell_id": random.choice(CELL_ID_PATTERNS)(),
        "tower_id": f"TOWER_{random.randint(1000, 9999)}",
        "site_id": f"SITE_{random.randint(100, 999)}",
        "rat_type": rat_type,
        "radio_access_technology": rat_type,
        "network_type": rat_type,
        
        # === LOCATION & QUALITY ===
        "lac": random.randint(1000, 9999),  # Location Area Code
        "ci": random.randint(10000, 99999),  # Cell Identity
        "signal_strength": random.randint(-120, -60),  # dBm
        "signal_quality": random.randint(0, 31),  # ASU
        
        # === SESSION STATUS ===
        "session_status": random.choices(
            ['NORMAL_RELEASE', 'TIMEOUT', 'USER_DISCONNECT', 'NETWORK_ERROR'],
            weights=[85, 5, 8, 2]
        )[0],
        "disconnect_reason": random.choice([0, 16, 17, 31, 34]),  # Standard disconnect codes
        
        # === VENDOR SPECIFIC (Examples) ===
        "vendor_field_1": f"VND_{random.randint(1000, 9999)}",
        "vendor_field_2": random.choice(['TYPE_A', 'TYPE_B', 'TYPE_C']),
        "qos_class": random.randint(1, 9),
        "traffic_class": random.choice(['CONVERSATIONAL', 'STREAMING', 'INTERACTIVE', 'BACKGROUND']),
        
        # === CHARGING & BILLING ===
        "charging_rule": f"RULE_{random.randint(100, 999)}",
        "tariff_plan": random.choice(['PREPAID', 'POSTPAID', 'ROAMING']),
        "data_allowance_mb": random.choice([1024, 2048, 5120, 10240, 'UNLIMITED']),
        
        # === DEVICE INFO ===
        "user_agent": fake.user_agent(),
        "device_type": random.choice(['SMARTPHONE', 'TABLET', 'LAPTOP', 'IOT_DEVICE']),
        "os_type": random.choice(['Android', 'iOS', 'Windows', 'Linux', 'Other']),
        
        # === GEOLOCATION ===
        "latitude": round(random.uniform(8.0, 37.0), 6),  # India latitude range
        "longitude": round(random.uniform(68.0, 97.0), 6),  # India longitude range
        "location_accuracy": random.randint(10, 1000),  # meters
        
        # === TIMESTAMPS (Multiple formats for testing) ===
        "timestamp_unix": int(session_start.timestamp()),
        "timestamp_iso": session_start.isoformat(),
        "timestamp_custom": session_start.strftime("%Y%m%d%H%M%S"),
        
        # === ALTERNATIVE NAMING CONVENTIONS ===
        # For testing different vendor formats
        "calling_party": user_info['msisdn'],
        "called_party_ip": dst_ip,
        "user_equipment_ip": src_ip,
        "ggsn_ip": nat_ip,
        "apn": random.choice(['internet', 'wap', 'mms', 'ims']),
        
        # === QUALITY METRICS ===
        "packet_loss": round(random.uniform(0, 5), 2),  # percentage
        "latency_ms": random.randint(10, 500),
        "jitter_ms": random.randint(1, 50),
        "throughput_kbps": random.randint(100, 100000),
    }

# Create realistic user pool for consistency
def create_user_pool(size=10000):
    users = []
    for _ in range(size):
        users.append({
            'msisdn': generate_msisdn(),
            'imsi': generate_imsi(), 
            'imei': generate_imei(),
            'private_ip': generate_private_ip()
        })
    return users

def generate_private_ip():
    # Generate from private IP ranges
    ranges = [
        "192.168.0.0/16",
        "10.0.0.0/8",
        "172.16.0.0/12"
    ]
    network = ipaddress.IPv4Network(random.choice(ranges))
    return str(network.network_address + random.randint(1, network.num_addresses - 2))

def generate_public_ip():
    # Generate realistic public IPs
    public_ranges = [
        "8.8.8.0/24",      # Google
        "1.1.1.0/24",      # Cloudflare  
        "203.0.113.0/24",  # Documentation
        "151.101.0.0/16",  # Fastly/Reddit
        "104.16.0.0/12",   # Cloudflare
        "13.107.0.0/16",   # Microsoft
        "140.82.112.0/20"  # GitHub
    ]
    range_choice = random.choice(public_ranges)
    return generate_ip_from_range(range_choice)

# Create different CSV variants for testing AI mapping
def create_csv_variants():
    """Create multiple CSV files with different vendor naming conventions"""
    
    variants = {
        'ericsson': {
            'filename': 'ipdr_ericsson_format.csv',
            'mapping': {
                'SUBSCRIBER_ID': 'subscriber_id',
                'SESSION_START_TIME': 'start_time', 
                'SESSION_END_TIME': 'end_time',
                'UPLINK_OCTETS': 'bytes_up',
                'DOWNLINK_OCTETS': 'bytes_down',
                'SERVED_MSISDN': 'msisdn',
                'PRIVATEIP': 'a_party_ip',
                'PUBLICIP': 'public_ip',
                'DESTINATION_IP': 'b_party_ip',
                'DESTINATION_PORT': 'b_party_port',
                'PROTOCOL': 'protocol'
            }
        },
        'nokia': {
            'filename': 'ipdr_nokia_format.csv',
            'mapping': {
                'UserEquipmentInfo': 'imsi',
                'ProcedureStartTime': 'start_time',
                'ProcedureEndTime': 'end_time', 
                'DataVolumeUplink': 'uplink_volume',
                'DataVolumeDownlink': 'downlink_volume',
                'MSISDN': 'msisdn',
                'SourceIP': 'source_ip',
                'NatIP': 'nat_ip',
                'DestinationIP': 'destination_ip',
                'DestinationPort': 'destination_port',
                'L4Protocol': 'l4_protocol'
            }
        },
        'huawei': {
            'filename': 'ipdr_huawei_format.csv',
            'mapping': {
                'User-Name': 'msisdn',
                'Acct-Session-Time': 'timestamp_unix',
                'Session-Timeout': 'duration_sec',
                'Acct-Input-Octets': 'tx_bytes',
                'Acct-Output-Octets': 'rx_bytes', 
                'Called-Station-Id': 'called_party_ip',
                'Calling-Station-Id': 'user_equipment_ip',
                'NAS-IP-Address': 'ggsn_ip',
                'Acct-Session-Id': 'session_id'
            }
        }
    }
    
    return variants

def generate_log_entry(base_time, user_pool):
    return generate_comprehensive_log_entry(base_time, user_pool)

# --- Main Generation Logic ---
print("🚀 Starting comprehensive IPDR data generation...")
print(f"📊 Generating {NUM_RECORDS:,} records...")

# Create user pool for realistic patterns
print("👥 Creating user pool...")
user_pool = create_user_pool(10000)
print(f"✅ Created {len(user_pool)} unique users")

base_time = datetime.now() - timedelta(days=7)  # Start a week ago

# Generate main comprehensive CSV
print(f"📄 Generating main file: {OUTPUT_CSV_FILE}...")
sample_record = generate_log_entry(base_time, user_pool)
fieldnames = list(sample_record.keys())

with open(OUTPUT_CSV_FILE, 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    
    for i in range(NUM_RECORDS):
        writer.writerow(generate_log_entry(base_time, user_pool))
        if (i + 1) % 100_000 == 0:
            print(f"  📝 Wrote {i+1:,}/{NUM_RECORDS:,} records ({((i+1)/NUM_RECORDS*100):.1f}%)")

# Generate JSON version (line-delimited for streaming)
print(f"🔗 Generating JSON file: {OUTPUT_JSON_FILE}...")
with open(OUTPUT_JSON_FILE, 'w', encoding='utf-8') as f:
    for i in range(NUM_RECORDS):
        json.dump(generate_log_entry(base_time, user_pool), f, default=str)
        f.write('\n')
        if (i + 1) % 100_000 == 0:
            print(f"  📝 Wrote {i+1:,}/{NUM_RECORDS:,} JSON records ({((i+1)/NUM_RECORDS*100):.1f}%)")

# Generate vendor-specific test files (smaller for testing)
print("🏭 Generating vendor-specific test files...")
variants = create_csv_variants()

for vendor_name, variant_info in variants.items():
    print(f"  📋 Creating {vendor_name} format...")
    filename = variant_info['filename']
    mapping = variant_info['mapping']
    
    # Generate smaller files for testing (1000 records each)
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        vendor_fieldnames = list(mapping.keys())
        writer = csv.DictWriter(f, fieldnames=vendor_fieldnames)
        writer.writeheader()
        
        for i in range(1000):  # Smaller test files
            full_record = generate_log_entry(base_time, user_pool)
            vendor_record = {}
            
            for vendor_field, source_field in mapping.items():
                vendor_record[vendor_field] = full_record.get(source_field, '')
            
            writer.writerow(vendor_record)

# Generate file summary
print("\n" + "="*60)
print("📊 GENERATION COMPLETE!")
print("="*60)
print(f"📄 Main CSV: {OUTPUT_CSV_FILE}")
print(f"🔗 Main JSON: {OUTPUT_JSON_FILE}")
print(f"📋 Test files: {', '.join([v['filename'] for v in variants.values()])}")
print(f"👥 Unique users: {len(user_pool):,}")
print(f"📝 Total records per file: {NUM_RECORDS:,}")
print(f"🏭 Vendor formats: {len(variants)}")
print(f"📊 Available columns: {len(fieldnames)}")

print("\n🎯 KEY FIELDS FOR TESTING:")
print("✅ a_party_id candidates:", [f for f in fieldnames if any(x in f.lower() for x in ['subscriber', 'msisdn', 'calling'])])
print("✅ src_ip candidates:", [f for f in fieldnames if any(x in f.lower() for x in ['a_party_ip', 'source', 'private', 'user_equipment'])])
print("✅ dst_ip candidates:", [f for f in fieldnames if any(x in f.lower() for x in ['b_party_ip', 'destination', 'server'])])

print("\n🤖 This data will test your AI mapping thoroughly!")
print("✨ Ready for IPDR processing pipeline testing!")