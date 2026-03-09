from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from core.db import Base

class Asset(Base):
    """Critical assets protected in Poland (Energy, Finance, etc.)"""
    __tablename__ = 'assets'
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)  # e.g., "PSE Energy"
    sector = Column(String)                         # e.g., "energy", "gov"
    criticality = Column(Float)                     # Risk multiplier (1.0 - 10.0)
    ip_range = Column(String)                       # Protected IP block or Domain

class RawEvent(Base):
    """Raw attack logs streaming from the collector"""
    __tablename__ = 'raw_events'
    
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())
    source_ip = Column(String, index=True)          # Attacker IP
    payload = Column(JSONB)                         # Full attack details in JSON
    status = Column(String, default="PENDING")      # PENDING or PROCESSED

class ScoredIntelligence(Base):
    """Approved and scored intelligence processed by the Risk Engine"""
    __tablename__ = 'scored_intelligence'
    
    id = Column(Integer, primary_key=True, index=True)
    event_id = Column(Integer, ForeignKey("raw_events.id"))
    threat_actor = Column(String, nullable=True)    # e.g., "Sandworm APT"
    final_score = Column(Float)                     # Final risk score (0 - 100)
    action_status = Column(String, default="LOGGED")# LOGGED, ALERTED, BLOCKED
    timestamp = Column(DateTime(timezone=True), server_default=func.now())