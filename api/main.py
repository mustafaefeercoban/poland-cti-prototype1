from fastapi import FastAPI
from sqlalchemy import select
from core.db import AsyncSessionLocal
from core.models import ScoredIntelligence, RawEvent

app = FastAPI(
    title="Poland CTI Platform API",
    description="Prototype 1 - External integration endpoint for Firewalls",
    version="1.0"
)

@app.get("/api/v1/blocked-ips")
async def get_blocked_ips():
    """
    Returns a unique list of all IP addresses that have a risk score >= 90 (BLOCKED).
    This endpoint can be consumed by Palo Alto, Fortinet, or iptables.
    """
    async with AsyncSessionLocal() as session:
        # Join RawEvent and ScoredIntelligence to get IPs of BLOCKED events
        query = (
            select(RawEvent.source_ip)
            .join(ScoredIntelligence, ScoredIntelligence.event_id == RawEvent.id)
            .where(ScoredIntelligence.action_status == "BLOCKED")
            .distinct()
        )
        result = await session.execute(query)
        blocked_ips = result.scalars().all()
        
        return {
            "status": "success",
            "count": len(blocked_ips),
            "threat_feed": blocked_ips
        }