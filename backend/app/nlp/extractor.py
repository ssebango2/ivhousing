"""
NLP-based housing attribute extraction engine

Extracts structured attributes from unstructured housing descriptions
with confidence scores and evidence snippets.
"""
import re
from typing import Dict, Optional, Tuple
from datetime import datetime


class HousingExtractor:
    """
    Extracts structured housing attributes from unstructured text.
    
    Each extraction includes:
    - value: The extracted value
    - confidence: Confidence score (0.0 to 1.0)
    - evidence: Text snippet that supports the extraction
    - source: Reference to where in the text this was found
    """
    
    def __init__(self):
        # Compile regex patterns for common patterns
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for extraction"""
        # Rent patterns
        self.rent_patterns = [
            re.compile(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:per\s*month|/mo|/month|monthly)', re.IGNORECASE),
            re.compile(r'rent[:\s]+\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', re.IGNORECASE),
            re.compile(r'\$(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)\s*(?:rent)', re.IGNORECASE),
        ]
        
        # Parking patterns
        self.parking_patterns = [
            (re.compile(r'parking[:\s]+(?:included|yes|available|provided)', re.IGNORECASE), 'available'),
            (re.compile(r'street\s+parking', re.IGNORECASE), 'street'),
            (re.compile(r'garage\s+parking', re.IGNORECASE), 'garage'),
            (re.compile(r'covered\s+parking', re.IGNORECASE), 'covered'),
            (re.compile(r'assigned\s+parking', re.IGNORECASE), 'assigned'),
            (re.compile(r'no\s+parking', re.IGNORECASE), 'none'),
            (re.compile(r'parking[:\s]+(?:not\s+)?(?:included|available)', re.IGNORECASE), 'none'),
        ]
        
        # Parking cost patterns
        self.parking_cost_patterns = [
            re.compile(r'parking[:\s]+\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', re.IGNORECASE),
            re.compile(r'parking\s+(?:cost|fee)[:\s]+\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', re.IGNORECASE),
        ]
        
        # Utilities patterns
        self.utilities_patterns = [
            (re.compile(r'utilities[:\s]+(?:included|paid|covered)', re.IGNORECASE), 'included'),
            (re.compile(r'utilities[:\s]+(?:not\s+)?(?:included|paid)', re.IGNORECASE), 'not_included'),
            (re.compile(r'(?:water|electric|gas|internet)[:\s]+(?:included|paid)', re.IGNORECASE), 'partial'),
        ]
        
        # Laundry patterns
        self.laundry_patterns = [
            (re.compile(r'in[-\s]?unit\s+(?:washer|laundry|w/d)', re.IGNORECASE), 'in_unit'),
            (re.compile(r'washer[/\s]?dryer\s+in\s+unit', re.IGNORECASE), 'in_unit'),
            (re.compile(r'shared\s+(?:laundry|washer)', re.IGNORECASE), 'shared'),
            (re.compile(r'laundry[:\s]+(?:on[-\s]?site|available|shared)', re.IGNORECASE), 'shared'),
            (re.compile(r'no\s+(?:laundry|washer)', re.IGNORECASE), 'none'),
        ]
        
        # Lease term patterns
        self.lease_term_patterns = [
            re.compile(r'(?:lease|term)[:\s]+(\d+)\s*(?:month|mo)', re.IGNORECASE),
            re.compile(r'(\d+)\s*(?:month|mo)\s*(?:lease|term)', re.IGNORECASE),
            re.compile(r'(\d+)\s*(?:month|mo)\s*(?:minimum|min)', re.IGNORECASE),
        ]
        
        # Deposit patterns
        self.deposit_patterns = [
            re.compile(r'deposit[:\s]+\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', re.IGNORECASE),
            re.compile(r'security\s+deposit[:\s]+\$?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)', re.IGNORECASE),
        ]
        
        # Pet policy patterns
        self.pet_patterns = [
            (re.compile(r'pet[:\s]+(?:friendly|allowed|welcome|ok)', re.IGNORECASE), 'pets_allowed'),
            (re.compile(r'no\s+pets', re.IGNORECASE), 'no_pets'),
            (re.compile(r'pet[:\s]+(?:not\s+)?(?:allowed|permitted)', re.IGNORECASE), 'no_pets'),
        ]
        
        # Bedrooms/bathrooms patterns
        self.bedroom_patterns = [
            re.compile(r'(\d+)\s*(?:bed|br|bedroom)', re.IGNORECASE),
            re.compile(r'(\d+)\s*/\s*(\d+(?:\.\d+)?)', re.IGNORECASE),  # "2/1" format
        ]
        
        self.bathroom_patterns = [
            re.compile(r'(\d+(?:\.\d+)?)\s*(?:bath|ba|bathroom)', re.IGNORECASE),
        ]
        
        # Availability date patterns
        self.availability_patterns = [
            re.compile(r'available[:\s]+(?:starting\s+)?(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})', re.IGNORECASE),
            re.compile(r'available[:\s]+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s+(\d{1,2})', re.IGNORECASE),
        ]
    
    def extract_all(self, text: str) -> Dict:
        """
        Extract all housing attributes from text.
        
        Returns a dictionary with extracted fields, each containing:
        - value: The extracted value
        - confidence: Confidence score (0.0 to 1.0)
        - evidence: Text snippet that supports extraction
        - source: Reference to source
        """
        if not text:
            return {}
        
        text_lower = text.lower()
        results = {}
        
        # Extract rent
        rent_result = self._extract_rent(text)
        if rent_result:
            results['rent'] = rent_result
        
        # Extract parking
        parking_result = self._extract_parking(text)
        if parking_result:
            results['parking'] = parking_result
        
        # Extract parking cost
        parking_cost_result = self._extract_parking_cost(text)
        if parking_cost_result:
            results['parking_cost'] = parking_cost_result
        
        # Extract utilities
        utilities_result = self._extract_utilities(text)
        if utilities_result:
            results['utilities'] = utilities_result
        
        # Extract laundry
        laundry_result = self._extract_laundry(text)
        if laundry_result:
            results['laundry'] = laundry_result
        
        # Extract lease term
        lease_term_result = self._extract_lease_term(text)
        if lease_term_result:
            results['lease_term'] = lease_term_result
        
        # Extract deposit
        deposit_result = self._extract_deposit(text)
        if deposit_result:
            results['deposit'] = deposit_result
        
        # Extract pet policy
        pet_result = self._extract_pet_policy(text)
        if pet_result:
            results['pet_policy'] = pet_result
        
        # Extract bedrooms
        bedroom_result = self._extract_bedrooms(text)
        if bedroom_result:
            results['bedrooms'] = bedroom_result
        
        # Extract bathrooms
        bathroom_result = self._extract_bathrooms(text)
        if bathroom_result:
            results['bathrooms'] = bathroom_result
        
        # Extract availability date
        availability_result = self._extract_availability(text)
        if availability_result:
            results['availability_date'] = availability_result
        
        return results
    
    def _extract_rent(self, text: str) -> Optional[Dict]:
        """Extract base rent"""
        for pattern in self.rent_patterns:
            match = pattern.search(text)
            if match:
                value_str = match.group(1).replace(',', '')
                try:
                    value = float(value_str)
                    # Get context around match
                    start = max(0, match.start() - 30)
                    end = min(len(text), match.end() + 30)
                    evidence = text[start:end].strip()
                    
                    return {
                        'value': value,
                        'confidence': 0.9,
                        'evidence': evidence,
                        'source': f'char_{match.start()}-{match.end()}'
                    }
                except ValueError:
                    continue
        return None
    
    def _extract_parking(self, text: str) -> Optional[Dict]:
        """Extract parking availability and type"""
        for pattern, parking_type in self.parking_patterns:
            match = pattern.search(text)
            if match:
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                evidence = text[start:end].strip()
                
                return {
                    'value': parking_type,
                    'confidence': 0.8,
                    'evidence': evidence,
                    'source': f'char_{match.start()}-{match.end()}'
                }
        return None
    
    def _extract_parking_cost(self, text: str) -> Optional[Dict]:
        """Extract parking cost"""
        for pattern in self.parking_cost_patterns:
            match = pattern.search(text)
            if match:
                value_str = match.group(1).replace(',', '')
                try:
                    value = float(value_str)
                    start = max(0, match.start() - 30)
                    end = min(len(text), match.end() + 30)
                    evidence = text[start:end].strip()
                    
                    return {
                        'value': value,
                        'confidence': 0.85,
                        'evidence': evidence,
                        'source': f'char_{match.start()}-{match.end()}'
                    }
                except ValueError:
                    continue
        return None
    
    def _extract_utilities(self, text: str) -> Optional[Dict]:
        """Extract utilities inclusion status"""
        for pattern, utility_status in self.utilities_patterns:
            match = pattern.search(text)
            if match:
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                evidence = text[start:end].strip()
                
                return {
                    'value': utility_status,
                    'confidence': 0.8,
                    'evidence': evidence,
                    'source': f'char_{match.start()}-{match.end()}'
                }
        return None
    
    def _extract_laundry(self, text: str) -> Optional[Dict]:
        """Extract laundry availability"""
        for pattern, laundry_type in self.laundry_patterns:
            match = pattern.search(text)
            if match:
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                evidence = text[start:end].strip()
                
                return {
                    'value': laundry_type,
                    'confidence': 0.75,
                    'evidence': evidence,
                    'source': f'char_{match.start()}-{match.end()}'
                }
        return None
    
    def _extract_lease_term(self, text: str) -> Optional[Dict]:
        """Extract lease term in months"""
        for pattern in self.lease_term_patterns:
            match = pattern.search(text)
            if match:
                try:
                    months = int(match.group(1))
                    start = max(0, match.start() - 30)
                    end = min(len(text), match.end() + 30)
                    evidence = text[start:end].strip()
                    
                    return {
                        'value': f"{months} months",
                        'confidence': 0.85,
                        'evidence': evidence,
                        'source': f'char_{match.start()}-{match.end()}'
                    }
                except (ValueError, IndexError):
                    continue
        return None
    
    def _extract_deposit(self, text: str) -> Optional[Dict]:
        """Extract security deposit"""
        for pattern in self.deposit_patterns:
            match = pattern.search(text)
            if match:
                value_str = match.group(1).replace(',', '')
                try:
                    value = float(value_str)
                    start = max(0, match.start() - 30)
                    end = min(len(text), match.end() + 30)
                    evidence = text[start:end].strip()
                    
                    return {
                        'value': value,
                        'confidence': 0.9,
                        'evidence': evidence,
                        'source': f'char_{match.start()}-{match.end()}'
                    }
                except ValueError:
                    continue
        return None
    
    def _extract_pet_policy(self, text: str) -> Optional[Dict]:
        """Extract pet policy"""
        for pattern, pet_status in self.pet_patterns:
            match = pattern.search(text)
            if match:
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                evidence = text[start:end].strip()
                
                return {
                    'value': pet_status,
                    'confidence': 0.8,
                    'evidence': evidence,
                    'source': f'char_{match.start()}-{match.end()}'
                }
        return None
    
    def _extract_bedrooms(self, text: str) -> Optional[Dict]:
        """Extract number of bedrooms"""
        for pattern in self.bedroom_patterns:
            match = pattern.search(text)
            if match:
                try:
                    bedrooms = int(match.group(1))
                    start = max(0, match.start() - 30)
                    end = min(len(text), match.end() + 30)
                    evidence = text[start:end].strip()
                    
                    return {
                        'value': bedrooms,
                        'confidence': 0.9,
                        'evidence': evidence,
                        'source': f'char_{match.start()}-{match.end()}'
                    }
                except (ValueError, IndexError):
                    continue
        return None
    
    def _extract_bathrooms(self, text: str) -> Optional[Dict]:
        """Extract number of bathrooms"""
        for pattern in self.bathroom_patterns:
            match = pattern.search(text)
            if match:
                try:
                    bathrooms = float(match.group(1))
                    start = max(0, match.start() - 30)
                    end = min(len(text), match.end() + 30)
                    evidence = text[start:end].strip()
                    
                    return {
                        'value': bathrooms,
                        'confidence': 0.9,
                        'evidence': evidence,
                        'source': f'char_{match.start()}-{match.end()}'
                    }
                except (ValueError, IndexError):
                    continue
        return None
    
    def _extract_availability(self, text: str) -> Optional[Dict]:
        """Extract availability date"""
        for pattern in self.availability_patterns:
            match = pattern.search(text)
            if match:
                date_str = match.group(1)
                start = max(0, match.start() - 30)
                end = min(len(text), match.end() + 30)
                evidence = text[start:end].strip()
                
                return {
                    'value': date_str,
                    'confidence': 0.7,
                    'evidence': evidence,
                    'source': f'char_{match.start()}-{match.end()}'
                }
        return None

