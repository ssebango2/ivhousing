"""
Listings API endpoints
"""
from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel, ConfigDict, field_serializer
from app.database import get_db
from app.models.listing import Listing
from app.services.listing_service import ListingService

router = APIRouter()
listing_service = ListingService()


class ListingCreate(BaseModel):
    source_url: Optional[str] = None
    source_type: Optional[str] = None
    raw_text: str
    address: Optional[str] = None
    base_rent: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[float] = None


class ListingResponse(BaseModel):
    id: int
    source_url: Optional[str] = None
    source_type: Optional[str] = None
    address: Optional[str] = None
    normalized_address: Optional[str] = None
    lat: Optional[float] = None
    lng: Optional[float] = None
    base_rent: Optional[float] = None
    bedrooms: Optional[int] = None
    bathrooms: Optional[float] = None
    extracted_fields: Optional[dict] = None
    net_monthly_cost: Optional[float] = None
    estimated_utilities: Optional[float] = None
    created_at: Optional[datetime] = None
    
    @field_serializer('created_at')
    def serialize_datetime(self, value: Optional[datetime], _info):
        if value is None:
            return None
        return value.isoformat()
    
    model_config = ConfigDict(from_attributes=True)


@router.post("/", response_model=ListingResponse)
async def create_listing(
    listing_data: ListingCreate,
    db: Session = Depends(get_db)
):
    """Create a new listing with automatic NLP extraction"""
    listing = listing_service.create_listing(
        db=db,
        source_url=listing_data.source_url,
        source_type=listing_data.source_type,
        raw_text=listing_data.raw_text,
        address=listing_data.address,
        base_rent=listing_data.base_rent,
        bedrooms=listing_data.bedrooms,
        bathrooms=listing_data.bathrooms
    )
    return listing


@router.get("/{listing_id}", response_model=ListingResponse)
async def get_listing(
    listing_id: int,
    db: Session = Depends(get_db)
):
    """Get a single listing by ID"""
    listing = db.query(Listing).filter(
        Listing.id == listing_id,
        Listing.is_active == 1
    ).first()
    
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    return listing


@router.get("/", response_model=List[ListingResponse])
async def list_listings(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    """List all active listings"""
    listings = db.query(Listing).filter(
        Listing.is_active == 1
    ).offset(skip).limit(limit).all()
    
    return listings


@router.delete("/{listing_id}")
async def delete_listing(
    listing_id: int,
    db: Session = Depends(get_db)
):
    """Soft delete a listing"""
    listing = db.query(Listing).filter(Listing.id == listing_id).first()
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    
    listing.is_active = 0
    db.commit()
    
    return {"message": "Listing deleted"}

