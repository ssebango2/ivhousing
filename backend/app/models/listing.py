"""
Listing database model
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.sql import func
from app.database import Base


class Listing(Base):
    __tablename__ = "listings"

    id = Column(Integer, primary_key=True, index=True)
    
    # Source information
    source_url = Column(String, nullable=True, index=True)
    source_type = Column(String, nullable=True)  # 'property_manager', 'facebook', 'zillow', 'pdf', etc.
    raw_text = Column(Text, nullable=True)
    normalized_text = Column(Text, nullable=True)
    
    # Location
    address = Column(String, nullable=True, index=True)
    normalized_address = Column(String, nullable=True, index=True)
    lat = Column(Float, nullable=True)
    lng = Column(Float, nullable=True)
    
    # Basic attributes
    base_rent = Column(Float, nullable=True)
    bedrooms = Column(Integer, nullable=True)
    bathrooms = Column(Float, nullable=True)  # Can be 1.5, 2.5, etc.
    
    # Extracted structured fields (JSON)
    extracted_fields = Column(JSON, nullable=True, default=dict)
    # Structure:
    # {
    #   "parking": {"value": "street", "confidence": 0.8, "evidence": "...", "source": "..."},
    #   "utilities": {"value": "not_included", "confidence": 0.9, "evidence": "...", "source": "..."},
    #   "laundry": {"value": "shared", "confidence": 0.7, "evidence": "...", "source": "..."},
    #   "lease_term": {"value": "12 months", "confidence": 0.85, "evidence": "...", "source": "..."},
    #   "deposit": {"value": 2000, "confidence": 0.9, "evidence": "...", "source": "..."},
    #   "pet_policy": {"value": "no_pets", "confidence": 0.8, "evidence": "...", "source": "..."},
    #   "availability_date": {"value": "2024-09-01", "confidence": 0.75, "evidence": "...", "source": "..."},
    #   "parking_cost": {"value": 0, "confidence": 0.8, "evidence": "...", "source": "..."}
    # }
    
    # Computed fields
    net_monthly_cost = Column(Float, nullable=True, index=True)
    estimated_utilities = Column(Float, nullable=True)  # Estimated if not included
    
    # Metadata
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    is_active = Column(Integer, default=1)  # 1 = active, 0 = inactive/deleted
    duplicate_of = Column(Integer, nullable=True)  # ID of canonical listing if this is a duplicate

