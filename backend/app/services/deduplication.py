"""
Deduplication service for detecting duplicate listings
"""
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from app.models.listing import Listing
from app.services.geocoding import GeocodingService


class DeduplicationService:
    """
    Detects duplicate listings based on:
    - Address similarity
    - Price similarity
    - Text embedding similarity (future enhancement)
    """
    
    def __init__(self):
        self.geocoding = GeocodingService()
    
    def find_duplicates(
        self, 
        db: Session, 
        listing: Listing,
        price_tolerance: float = 0.1  # 10% price difference tolerance
    ) -> List[Listing]:
        """
        Find potential duplicates of a listing.
        
        Args:
            db: Database session
            listing: Listing to check for duplicates
            price_tolerance: Maximum price difference ratio (0.1 = 10%)
        
        Returns:
            List of potential duplicate listings
        """
        duplicates = []
        
        if not listing.normalized_address:
            return duplicates
        
        # Find listings with similar normalized address
        similar_listings = db.query(Listing).filter(
            Listing.id != listing.id,
            Listing.is_active == 1,
            Listing.normalized_address.like(f"%{listing.normalized_address[:20]}%")
        ).all()
        
        for candidate in similar_listings:
            # Check price similarity
            if listing.base_rent and candidate.base_rent:
                price_diff = abs(listing.base_rent - candidate.base_rent) / max(listing.base_rent, candidate.base_rent)
                if price_diff <= price_tolerance:
                    duplicates.append(candidate)
            elif listing.normalized_address == candidate.normalized_address:
                # Same address, even without price
                duplicates.append(candidate)
        
        return duplicates
    
    def mark_as_duplicate(self, db: Session, listing: Listing, canonical_id: int):
        """
        Mark a listing as a duplicate of another listing.
        
        Args:
            db: Database session
            listing: Listing to mark as duplicate
            canonical_id: ID of the canonical listing
        """
        listing.duplicate_of = canonical_id
        listing.is_active = 0  # Deactivate duplicate
        db.commit()

