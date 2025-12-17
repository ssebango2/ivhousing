"""
Listing service for managing housing listings
"""
from typing import Optional, Dict, List
from sqlalchemy.orm import Session
from app.models.listing import Listing
from app.models.extraction_log import ExtractionLog
from app.nlp.extractor import HousingExtractor
from app.services.cost_model import CostModel
from app.services.geocoding import GeocodingService
from app.services.deduplication import DeduplicationService


class ListingService:
    """Service for managing listings with NLP extraction and cost calculation"""
    
    def __init__(self):
        self.extractor = HousingExtractor()
        self.cost_model = CostModel()
        self.geocoding = GeocodingService()
        self.deduplication = DeduplicationService()
    
    def create_listing(
        self,
        db: Session,
        source_url: Optional[str],
        source_type: Optional[str],
        raw_text: str,
        address: Optional[str] = None,
        base_rent: Optional[float] = None,
        bedrooms: Optional[int] = None,
        bathrooms: Optional[float] = None
    ) -> Listing:
        """
        Create a new listing with NLP extraction and cost calculation.
        
        Args:
            db: Database session
            source_url: URL of the source listing
            source_type: Type of source ('property_manager', 'facebook', etc.)
            raw_text: Raw text content of the listing
            address: Address if known
            base_rent: Base rent if known
            bedrooms: Number of bedrooms if known
            bathrooms: Number of bathrooms if known
        
        Returns:
            Created listing
        """
        # Normalize text
        normalized_text = raw_text.strip() if raw_text else ""
        
        # Extract structured fields using NLP
        extracted_fields = self.extractor.extract_all(normalized_text)
        
        # Extract base rent if not provided
        if base_rent is None and 'rent' in extracted_fields:
            rent_data = extracted_fields['rent']
            if isinstance(rent_data, dict) and 'value' in rent_data:
                base_rent = float(rent_data['value'])
        
        # Extract bedrooms/bathrooms if not provided
        if bedrooms is None and 'bedrooms' in extracted_fields:
            bedroom_data = extracted_fields['bedrooms']
            if isinstance(bedroom_data, dict) and 'value' in bedroom_data:
                bedrooms = int(bedroom_data['value'])
        
        if bathrooms is None and 'bathrooms' in extracted_fields:
            bathroom_data = extracted_fields['bathrooms']
            if isinstance(bathroom_data, dict) and 'value' in bathroom_data:
                bathrooms = float(bathroom_data['value'])
        
        # Normalize address
        normalized_address = None
        if address:
            normalized_address = self.geocoding.normalize_address(address)
        
        # Geocode address
        lat, lng = None, None
        if address:
            coords = self.geocoding.geocode_address(address)
            if coords:
                lat, lng = coords
        
        # Calculate net cost
        cost_breakdown = self.cost_model.calculate_net_cost(
            base_rent,
            extracted_fields
        )
        
        # Create listing
        listing = Listing(
            source_url=source_url,
            source_type=source_type,
            raw_text=raw_text,
            normalized_text=normalized_text,
            address=address,
            normalized_address=normalized_address,
            lat=lat,
            lng=lng,
            base_rent=base_rent,
            bedrooms=bedrooms,
            bathrooms=bathrooms,
            extracted_fields=extracted_fields,
            net_monthly_cost=cost_breakdown['net_cost'],
            estimated_utilities=cost_breakdown['utilities_cost'] if cost_breakdown['utilities_estimated'] else None
        )
        
        db.add(listing)
        db.flush()  # Get the ID
        
        # Log extractions
        for field_name, field_data in extracted_fields.items():
            if isinstance(field_data, dict):
                log = ExtractionLog(
                    listing_id=listing.id,
                    field_name=field_name,
                    extracted_value=str(field_data.get('value', '')),
                    confidence_score=field_data.get('confidence', 0.0),
                    evidence_snippet=field_data.get('evidence', ''),
                    source_reference=field_data.get('source', ''),
                    model_version='1.0'
                )
                db.add(log)
        
        db.commit()
        db.refresh(listing)
        
        # Check for duplicates
        duplicates = self.deduplication.find_duplicates(db, listing)
        if duplicates:
            # For now, just log - could mark as duplicate or merge
            print(f"Found {len(duplicates)} potential duplicates for listing {listing.id}")
        
        return listing
    
    def update_listing(
        self,
        db: Session,
        listing_id: int,
        updates: Dict
    ) -> Optional[Listing]:
        """Update a listing"""
        listing = db.query(Listing).filter(Listing.id == listing_id).first()
        if not listing:
            return None
        
        # Update fields
        for key, value in updates.items():
            if hasattr(listing, key):
                setattr(listing, key, value)
        
        # Recalculate net cost if relevant fields changed
        if any(k in updates for k in ['base_rent', 'extracted_fields']):
            cost_breakdown = self.cost_model.calculate_net_cost(
                listing.base_rent,
                listing.extracted_fields
            )
            listing.net_monthly_cost = cost_breakdown['net_cost']
            listing.estimated_utilities = cost_breakdown['utilities_cost'] if cost_breakdown['utilities_estimated'] else None
        
        db.commit()
        db.refresh(listing)
        return listing

