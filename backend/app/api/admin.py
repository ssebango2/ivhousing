"""
Admin API endpoints for review and correction
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.models.listing import Listing
from app.models.admin_correction import AdminCorrection
from app.models.extraction_log import ExtractionLog
from app.api.listings import ListingResponse
from app.services.listing_service import ListingService

router = APIRouter()
listing_service = ListingService()


class FieldCorrection(BaseModel):
    field_name: str
    corrected_value: str
    correction_reason: Optional[str] = None
    corrected_by: Optional[str] = None


class CorrectionResponse(BaseModel):
    id: int
    listing_id: int
    field_name: str
    original_value: Optional[str]
    corrected_value: str
    correction_reason: Optional[str]
    corrected_by: Optional[str]
    created_at: Optional[str]
    
    class Config:
        from_attributes = True


@router.post("/listings/{listing_id}/correct", response_model=CorrectionResponse)
async def correct_field(
    listing_id: int,
    correction: FieldCorrection,
    db: Session = Depends(get_db)
):
    """
    Correct an extracted field value.
    Creates an admin correction record and updates the listing.
    """
    listing = db.query(Listing).filter(Listing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    # Get original value
    original_value = None
    if listing.extracted_fields and correction.field_name in listing.extracted_fields:
        field_data = listing.extracted_fields[correction.field_name]
        if isinstance(field_data, dict):
            original_value = str(field_data.get('value', ''))
    
    # Create correction record
    admin_correction = AdminCorrection(
        listing_id=listing_id,
        field_name=correction.field_name,
        original_value=original_value,
        corrected_value=correction.corrected_value,
        correction_reason=correction.correction_reason,
        corrected_by=correction.corrected_by or "admin"
    )
    db.add(admin_correction)
    
    # Update listing's extracted_fields
    if not listing.extracted_fields:
        listing.extracted_fields = {}
    
    if correction.field_name not in listing.extracted_fields:
        listing.extracted_fields[correction.field_name] = {}
    
    listing.extracted_fields[correction.field_name]['value'] = correction.corrected_value
    listing.extracted_fields[correction.field_name]['confidence'] = 1.0  # Manual correction = 100% confidence
    listing.extracted_fields[correction.field_name]['evidence'] = f"Admin correction by {correction.corrected_by or 'admin'}"
    listing.extracted_fields[correction.field_name]['source'] = 'admin_correction'
    
    # Recalculate net cost if relevant field changed
    if correction.field_name in ['rent', 'parking_cost', 'utilities']:
        from app.services.cost_model import CostModel
        cost_model = CostModel()
        cost_breakdown = cost_model.calculate_net_cost(
            listing.base_rent,
            listing.extracted_fields
        )
        listing.net_monthly_cost = cost_breakdown['net_cost']
        listing.estimated_utilities = cost_breakdown['utilities_cost'] if cost_breakdown['utilities_estimated'] else None
    
    db.commit()
    db.refresh(admin_correction)
    
    return admin_correction


@router.get("/listings/{listing_id}/extractions", response_model=List[dict])
async def get_extraction_logs(
    listing_id: int,
    db: Session = Depends(get_db)
):
    """Get extraction logs for a listing"""
    logs = db.query(ExtractionLog).filter(
        ExtractionLog.listing_id == listing_id
    ).all()
    
    return [
        {
            "id": log.id,
            "field_name": log.field_name,
            "extracted_value": log.extracted_value,
            "confidence_score": log.confidence_score,
            "evidence_snippet": log.evidence_snippet,
            "source_reference": log.source_reference,
            "model_version": log.model_version,
            "created_at": log.created_at.isoformat() if log.created_at else None
        }
        for log in logs
    ]


@router.get("/listings/{listing_id}/corrections", response_model=List[CorrectionResponse])
async def get_corrections(
    listing_id: int,
    db: Session = Depends(get_db)
):
    """Get all corrections for a listing"""
    corrections = db.query(AdminCorrection).filter(
        AdminCorrection.listing_id == listing_id
    ).all()
    
    return corrections


@router.get("/listings/low-confidence", response_model=List[ListingResponse])
async def get_low_confidence_listings(
    min_confidence: float = 0.7,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """
    Get listings with low confidence extractions that need review.
    """
    # This is a simplified version - in production, you'd query extraction_logs
    # and join with listings to find those with low confidence scores
    listings = db.query(Listing).filter(
        Listing.is_active == 1
    ).limit(limit).all()
    
    # Filter for low confidence (simplified - check if any field has low confidence)
    low_confidence_listings = []
    for listing in listings:
        if listing.extracted_fields:
            for field_name, field_data in listing.extracted_fields.items():
                if isinstance(field_data, dict):
                    confidence = field_data.get('confidence', 1.0)
                    if confidence < min_confidence:
                        low_confidence_listings.append(listing)
                        break
    
    return low_confidence_listings

