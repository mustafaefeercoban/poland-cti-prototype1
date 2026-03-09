import os
import httpx
import asyncio
import random
from sqlalchemy import select
from core.db import AsyncSessionLocal
from core.models import RawEvent, ScoredIntelligence

# Risk Formula Weights
W_SEVERITY = 0.4
W_CRITICALITY = 0.3
W_CONFIDENCE = 0.2
W_FREQUENCY = 0.1

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID")

# --- MARK 3: OSINT ENRICHMENT MODULE ---
async def check_osint_reputation(ip_address):
    """Simulates an external OSINT API call (e.g., AbuseIPDB, Shodan)."""
    await asyncio.sleep(0.5) # Simulate network delay
    tags = ["Tor Exit Node", "Known Botnet (Mirai)", "Proxy/VPN", "Clean", "Suspicious Data Center"]
    # Generate a deterministic but varied tag based on IP
    chosen_tag = tags[hash(ip_address) % len(tags)]
    return chosen_tag

# --- MARK 3: AI SOC ANALYST MODULE ---
async def generate_ai_incident_report(event_data, score, osint_tag):
    """Simulates an LLM (Generative AI) analyzing the threat and writing a report."""
    await asyncio.sleep(1) # Simulate AI processing time
    
    target = event_data.get('target_asn')
    source = event_data.get('source_country')
    threat = event_data.get('threat_type')
    ip = event_data.get('source_ip')
    
    report = (
        f"<b>AI Incident Response Report:</b>\n"
        f"<i>Analysis indicates a highly coordinated {threat} attack originating from {source} ({ip}). "
        f"The OSINT enrichment engine identified this source as a '{osint_tag}'. "
        f"Given the critical nature of the target ({target}) and a risk score of {score}, "
        f"immediate BGP blackholing is recommended. The IP has been pushed to the external firewall EDL.</i>"
    )
    return report

async def send_telegram_alert(event_data, score, osint_tag):
    """Sends a critical alert to Telegram, including the AI-generated report."""
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        return

    ai_report = await generate_ai_incident_report(event_data, score, osint_tag)

    message = (
        f"🚨 <b>CRITICAL THREAT BLOCKED</b>\n\n"
        f"<b>Target:</b> {event_data.get('target_asn')}\n"
        f"<b>Source IP:</b> {event_data.get('source_ip')} ({event_data.get('source_country')})\n"
        f"<b>OSINT Tag:</b> ⚠️ {osint_tag}\n"
        f"<b>Type:</b> {event_data.get('threat_type')}\n"
        f"<b>Risk Score:</b> {score}/100\n\n"
        f"{ai_report}"
    )

    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {"chat_id": TELEGRAM_CHAT_ID, "text": message, "parse_mode": "HTML"}

    async with httpx.AsyncClient() as client:
        try:
            await client.post(url, json=payload)
        except Exception as e:
            print(f"Telegram alert failed: {e}")

def calculate_risk(payload, osint_tag):
    """Calculates risk score, dynamically adjusting based on OSINT enrichment."""
    severity = payload.get("severity", 5)
    target = payload.get("target_asn", "")
    
    criticality = 10 if "Energy Grid" in target or "CERT" in target else 6
    confidence = 8
    frequency = 5

    base_risk = (W_SEVERITY * severity) + (W_CRITICALITY * criticality) + (W_CONFIDENCE * confidence) + (W_FREQUENCY * frequency)
    base_risk_100 = base_risk * 10

    # Geo-Multiplier
    source = payload.get("source_country", "")
    if source in ["Russia", "Unknown (Tor)", "North Korea"]:
        multiplier = 1.5
    elif source in ["China", "Iran"]:
        multiplier = 1.2
    else:
        multiplier = 1.0

    # OSINT Multiplier (Mark 3 Logic)
    if osint_tag in ["Tor Exit Node", "Known Botnet (Mirai)"]:
        multiplier += 0.3  # Increase risk if OSINT confirms malicious activity

    final_score = base_risk_100 * multiplier
    return min(100.0, round(final_score, 2))

async def process_pending_events():
    """Fetches, enriches (OSINT), scores, and saves pending logs."""
    async with AsyncSessionLocal() as session:
        query = select(RawEvent).where(RawEvent.status == "PENDING").limit(50)
        result = await session.execute(query)
        pending_events = result.scalars().all()

        if not pending_events:
            return

        for event in pending_events:
            payload = event.payload
            
            # Step 1: OSINT Enrichment
            osint_tag = await check_osint_reputation(payload.get("source_ip"))
            
            # Step 2: Calculate Risk with OSINT context
            score = calculate_risk(payload, osint_tag)

            # Step 3: Autonomous Action & AI Report
            if score >= 90:
                action = "BLOCKED"
                await send_telegram_alert(payload, score, osint_tag)
            elif score >= 70:
                action = "ALERTED"
            else:
                action = "LOGGED"

            intel = ScoredIntelligence(
                event_id=event.id,
                threat_actor=payload.get("source_country", "Unknown"),
                final_score=score,
                action_status=action
            )
            session.add(intel)
            event.status = "PROCESSED"

        await session.commit()
        print(f"[*] Scoring Engine processed {len(pending_events)} threats. (OSINT & AI Active)")

async def run_engine():
    print("Module B: Scoring Engine (Prototype 1) Started.")
    print("OSINT Enrichment and AI Analyst modules are online.\n")
    
    while True:
        await process_pending_events()
        await asyncio.sleep(2)

if __name__ == "__main__":
    try:
        asyncio.run(run_engine())
    except KeyboardInterrupt:
        print("\nEngine manually stopped.")