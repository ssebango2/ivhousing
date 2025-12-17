"""
Geocoding service for converting addresses to lat/lng coordinates
"""
from typing import Optional, Tuple
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut, GeocoderServiceError
import time


class GeocodingService:
    """
    Geocoding service using Nominatim (OpenStreetMap).
    For production, consider using Google Maps API or similar.
    """
    
    def __init__(self, user_agent: str = "iv-housing-platform"):
        self.geolocator = Nominatim(user_agent=user_agent)
    
    def geocode_address(self, address: str, city: str = "Isla Vista, CA") -> Optional[Tuple[float, float]]:
        """
        Geocode an address to lat/lng coordinates.
        
        Args:
            address: Street address
            city: City and state (defaults to Isla Vista, CA)
        
        Returns:
            Tuple of (lat, lng) or None if geocoding fails
        """
        if not address:
            return None
        
        # Combine address with city
        full_address = f"{address}, {city}"
        
        try:
            location = self.geolocator.geocode(full_address, timeout=10)
            if location:
                return (location.latitude, location.longitude)
        except (GeocoderTimedOut, GeocoderServiceError) as e:
            print(f"Geocoding error for {full_address}: {e}")
            time.sleep(1)  # Rate limiting
            return None
        
        return None
    
    def normalize_address(self, address: str) -> str:
        """
        Normalize address format for deduplication.
        
        Args:
            address: Raw address string
        
        Returns:
            Normalized address string
        """
        if not address:
            return ""
        
        # Convert to lowercase
        normalized = address.lower().strip()
        
        # Common abbreviations
        replacements = {
            'st.': 'street',
            'ave.': 'avenue',
            'ave': 'avenue',
            'blvd.': 'boulevard',
            'blvd': 'boulevard',
            'dr.': 'drive',
            'dr': 'drive',
            'rd.': 'road',
            'rd': 'road',
            'apt.': 'apartment',
            'apt': 'apartment',
            '#': 'apartment',
        }
        
        for abbrev, full in replacements.items():
            normalized = normalized.replace(abbrev, full)
        
        # Remove extra whitespace
        normalized = ' '.join(normalized.split())
        
        return normalized

