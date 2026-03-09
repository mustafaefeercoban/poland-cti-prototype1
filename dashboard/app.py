import time
import asyncio
import pandas as pd
import streamlit as st
from sqlalchemy import select
from core.db import AsyncSessionLocal
from core.models import ScoredIntelligence, RawEvent

# Page Configuration
st.set_page_config(page_title="CTI War Room", layout="wide")

# Country Coordinates for the Map
GEO_COORDS = {
    "Russia": {"lat": 61.5240, "lon": 105.3188},
    "China": {"lat": 35.8617, "lon": 104.1954},
    "North Korea": {"lat": 40.3399, "lon": 127.5101},
    "Iran": {"lat": 32.4279, "lon": 53.6880},
    "USA": {"lat": 37.0902, "lon": -95.7129},
    "Germany": {"lat": 51.1657, "lon": 10.4515},
    "Unknown (Tor)": {"lat": 0.0, "lon": 0.0} # Represented in the ocean
}

async def fetch_threat_data():
    """Fetches the latest processed threats from the database."""
    async with AsyncSessionLocal() as session:
        query = (
            select(ScoredIntelligence, RawEvent)
            .join(RawEvent, ScoredIntelligence.event_id == RawEvent.id)
            .order_by(ScoredIntelligence.timestamp.desc())
            .limit(50)
        )
        result = await session.execute(query)
        rows = result.all()
        
        data = []
        map_data = []
        
        for intel, raw in rows:
            country = raw.payload.get("source_country", "Unknown")
            
            # Data for the table
            data.append({
                "Time": intel.timestamp.strftime("%H:%M:%S"),
                "Threat Actor": intel.threat_actor,
                "Source IP": raw.source_ip,
                "Target ASN": raw.payload.get("target_asn"),
                "Attack Type": raw.payload.get("threat_type"),
                "Risk Score": intel.final_score,
                "Action Status": intel.action_status
            })
            
            # Data for the map (only if coordinates exist)
            if country in GEO_COORDS:
                map_data.append({
                    "lat": GEO_COORDS[country]["lat"],
                    "lon": GEO_COORDS[country]["lon"],
                    "score": intel.final_score
                })
                
        return pd.DataFrame(data), pd.DataFrame(map_data)

# --- UI DESIGN ---
st.title("Poland Cyber Threat Map - Prototype 1")
st.markdown("Real-time threat intelligence dashboard with geospatial tracking and autonomous response.")

# Fetch Data
df, map_df = asyncio.run(fetch_threat_data())

# Top Metrics
if not df.empty:
    col1, col2, col3 = st.columns(3)
    col1.metric("Avg Risk (Last 50 Events)", f"{df['Risk Score'].mean():.1f} / 100")
    col2.metric("Critical Threats Blocked", len(df[df['Action Status'] == 'BLOCKED']))
    col3.metric("Top Targeted ASN", df['Target ASN'].mode()[0] if not df['Target ASN'].mode().empty else "N/A")

st.divider()

# --- GEOSPATIAL MAP ---
st.subheader("Global Threat Origins")
if not map_df.empty:
    # Streamlit built-in map
    st.map(map_df, color="#ff4b4b", zoom=1)
else:
    st.info("Awaiting geospatial data...")

st.divider()

# --- TABLES & CHARTS ---
left_col, right_col = st.columns([2, 1])

with left_col:
    st.subheader("Live Threat Feed")
    def color_high_risk(val):
        color = '#ff4b4b' if val == 'BLOCKED' else ''
        return f'background-color: {color}'
    
    if not df.empty:
        st.dataframe(
            df.style.map(color_high_risk, subset=['Action Status']),
            use_container_width=True,
            hide_index=True
        )

with right_col:
    st.subheader("Actor Distribution")
    if not df.empty:
        actor_counts = df["Threat Actor"].value_counts()
        st.bar_chart(actor_counts, color="#ff4b4b")

# --- AUTO-REFRESH ---
st.caption("Radar is autonomously updating every 3 seconds...")
time.sleep(3)
st.rerun()