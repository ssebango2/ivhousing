"""
Extraction log model for tracking NLP extraction results
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class ExtractionLog(Base):
    __tablename__ = "extraction_logs"

    id = Column(Integer, primary_key=True, index=True)
    listing_id = Column(Integer, ForeignKey("listings.id"), nullable=False, index=True)
    
    field_name = Column(String, nullable=False)  # 'parking', 'utilities', etc.
    extracted_value = Column(Text, nullable=True)  # The extracted value
    confidence_score = Column(Float, nullable=True)  # 0.0 to 1.0
    evidence_snippet = Column(Text, nullable=True)  # Text snippet that supports extraction
    source_reference = Column(String, nullable=True)  # Reference to source text location
    
    model_version = Column(String, nullable=True)  # Version of extraction model used
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    listing = relationship("Listing", backref="extraction_logs")

