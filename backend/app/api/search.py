"""
Search API endpoints
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, func
from app.database import get_db, engine
from app.models.listing import Listing
from app.api.listings import ListingResponse

router = APIRouter()


@router.get("/", response_model=List[ListingResponse])
async def search_listings(
    min_rent: Optional[float] = Query(None, description="Minimum base rent"),
    max_rent: Optional[float] = Query(None, description="Maximum base rent"),
    min_net_cost: Optional[float] = Query(None, description="Minimum net monthly cost"),
    max_net_cost: Optional[float] = Query(None, description="Maximum net monthly cost"),
    bedrooms: Optional[int] = Query(None, description="Number of bedrooms"),
    bathrooms: Optional[float] = Query(None, description="Number of bathrooms"),
    parking_required: Optional[bool] = Query(None, description="Parking required"),
    laundry_type: Optional[str] = Query(None, description="Laundry type: in_unit, shared, none"),
    limit: int = Query(100, description="Maximum number of results"),
    skip: int = Query(0, description="Number of results to skip"),
    db: Session = Depends(get_db)
):
    """
    Search listings with structured filters.
    
    Supports filtering by:
    - Rent range (base rent)
    - Net cost range (includes parking and utilities)
    - Bedrooms/bathrooms
    - Parking availability
    - Laundry type
    """
    query = db.query(Listing).filter(Listing.is_active == 1)
    
    # Rent filters
    if min_rent is not None:
        query = query.filter(Listing.base_rent >= min_rent)
    if max_rent is not None:
        query = query.filter(Listing.base_rent <= max_rent)
    
    # Net cost filters
    if min_net_cost is not None:
        query = query.filter(Listing.net_monthly_cost >= min_net_cost)
    if max_net_cost is not None:
        query = query.filter(Listing.net_monthly_cost <= max_net_cost)
    
    # Bedrooms/bathrooms
    if bedrooms is not None:
        query = query.filter(Listing.bedrooms == bedrooms)
    if bathrooms is not None:
        query = query.filter(Listing.bathrooms == bathrooms)
    
    # Parking filter (check extracted_fields JSON)
    # SQLite JSON handling
    if parking_required is not None:
        if parking_required:
            # Parking must be available (not 'none')
            # Use JSON_EXTRACT for SQLite compatibility
            query = query.filter(
                func.json_extract(Listing.extracted_fields, '$.parking.value') != 'none'
            ).filter(
                func.json_extract(Listing.extracted_fields, '$.parking.value').isnot(None)
            )
        else:
            # No parking required - no filter
            pass
    
    # Laundry filter
    if laundry_type is not None:
        query = query.filter(
            func.json_extract(Listing.extracted_fields, '$.laundry.value') == laundry_type
        )
    
    listings = query.offset(skip).limit(limit).all()
    return listings


@router.get("/map", response_model=List[ListingResponse])
async def get_listings_for_map(
    north: float = Query(..., description="Northern boundary latitude"),
    south: float = Query(..., description="Southern boundary latitude"),
    east: float = Query(..., description="Eastern boundary longitude"),
    west: float = Query(..., description="Western boundary longitude"),
    db: Session = Depends(get_db)
):
    """
    Get listings within a map bounding box.
    Useful for map view with clustering.
    """
    query = db.query(Listing).filter(
        Listing.is_active == 1,
        Listing.lat.isnot(None),
        Listing.lng.isnot(None),
        Listing.lat >= south,
        Listing.lat <= north,
        Listing.lng >= west,
        Listing.lng <= east
    )
    
    listings = query.all()
    return listings

