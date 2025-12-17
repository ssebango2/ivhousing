"""
Data ingestion API endpoints
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.database import get_db
from app.services.ingestion import IngestionService
from app.services.listing_service import ListingService
from app.api.listings import ListingResponse

router = APIRouter()
ingestion_service = IngestionService()
listing_service = ListingService()


class IngestFromURLRequest(BaseModel):
    url: str
    address: Optional[str] = None


class IngestFromTextRequest(BaseModel):
    text: str
    source_url: Optional[str] = None
    source_type: Optional[str] = None
    address: Optional[str] = None


@router.post("/url", response_model=ListingResponse)
async def ingest_from_url(
    request: IngestFromURLRequest,
    db: Session = Depends(get_db)
):
    """
    Ingest a listing from a URL.
    Fetches the page, extracts text, and creates a listing with NLP extraction.
    """
    try:
        # Fetch and extract content
        content = ingestion_service.ingest_from_url(request.url)
        
        # Try to extract address if not provided
        address = request.address
        if not address:
            address = ingestion_service.extract_address_from_text(content['raw_text'])
        
        # Create listing
        listing = listing_service.create_listing(
            db=db,
            source_url=content['source_url'],
            source_type=content['source_type'],
            raw_text=content['raw_text'],
            address=address
        )
        
        return listing
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/text", response_model=ListingResponse)
async def ingest_from_text(
    request: IngestFromTextRequest,
    db: Session = Depends(get_db)
):
    """
    Ingest a listing from raw text (e.g., from Facebook post, PDF, manual input).
    """
    listing = listing_service.create_listing(
        db=db,
        source_url=request.source_url,
        source_type=request.source_type or 'manual',
        raw_text=request.text,
        address=request.address
    )
    
    return listing

