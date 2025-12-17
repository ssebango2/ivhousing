"""
Admin correction model for tracking manual corrections
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class AdminCorrection(Base):
    __tablename__ = "admin_corrections"

    id = Column(Integer, primary_key=True, index=True)
    listing_id = Column(Integer, ForeignKey("listings.id"), nullable=False, index=True)
    
    field_name = Column(String, nullable=False)  # Field that was corrected
    original_value = Column(Text, nullable=True)  # Original extracted value
    corrected_value = Column(Text, nullable=False)  # Corrected value
    correction_reason = Column(Text, nullable=True)  # Why the correction was made
    
    corrected_by = Column(String, nullable=True)  # Admin username/identifier
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationship
    listing = relationship("Listing", backref="admin_corrections")

