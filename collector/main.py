import asyncio
import random
from datetime import datetime, timezone
from core.db import AsyncSessionLocal
from core.models import RawEvent

# Mock data pool for scenario generation
POLISH_ASNS = ["AS5617 (Orange Polska)", "AS12741 (CERT/NASK)", "AS12912 (Polkomtel)", "AS13110 (T-Mobile PL)", "AS-PSE (Energy Grid)"]
THREAT_TYPES = ["DDoS", "Port Scan", "Brute Force", "SQL Injection", "Malware Callback"]
MITRE_TECHNIQUES = ["T1190 (Exploit Public-Facing App)", "T1046 (Network Service Scanning)", "T1110 (Brute Force)", "T1071 (Application Layer Protocol)"]
SOURCE_COUNTRIES = ["Russia", "China", "North Korea", "Iran", "Unknown (Tor)", "USA", "Germany"]

async def generate_mock_event():
    """Generates a random cyber threat profile."""
    return {
        "source_ip": f"{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}",
        "target_asn": random.choice(POLISH_ASNS),
        "threat_type": random.choice(THREAT_TYPES),
        "mitre_technique": random.choice(MITRE_TECHNIQUES),
        "source_country": random.choice(SOURCE_COUNTRIES),
        "severity": random.randint(1, 10),
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

async def run_collector():
    print("Module A: Collector Started.")
    print("Streaming mock cyber attack logs to the database... (Press Ctrl+C to stop)\n")
    
    while True:
        event_data = await generate_mock_event()
        
        async with AsyncSessionLocal() as session:
            new_event = RawEvent(
                source_ip=event_data["source_ip"],
                payload=event_data
            )
            session.add(new_event)
            await session.commit()
            
            print(f"[+] Threat Detected: {event_data['source_country']} -> {event_data['target_asn']} | Type: {event_data['threat_type']}")
        
        await asyncio.sleep(random.uniform(0.5, 2.0))

if __name__ == "__main__":
    try:
        asyncio.run(run_collector())
    except KeyboardInterrupt:
        print("\nCollector manually stopped.")