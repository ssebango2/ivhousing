"""
Data ingestion service for scraping and processing listings from various sources
"""
from typing import Optional, Dict
from bs4 import BeautifulSoup
import requests
from urllib.parse import urlparse
import re


class IngestionService:
    """
    Ingests listings from various sources:
    - HTML pages (property manager sites)
    - Facebook posts (manual input for POC)
    - PDFs (manual input for POC)
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def ingest_from_url(self, url: str) -> Dict[str, str]:
        """
        Ingest listing data from a URL.
        
        Args:
            url: URL to scrape
        
        Returns:
            Dictionary with:
            - raw_text: Extracted text content
            - source_url: Original URL
            - source_type: Type of source
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'lxml')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Extract text
            text = soup.get_text()
            
            # Clean up whitespace
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Determine source type
            source_type = self._detect_source_type(url)
            
            return {
                'raw_text': text,
                'source_url': url,
                'source_type': source_type
            }
        
        except requests.RequestException as e:
            raise Exception(f"Failed to fetch URL {url}: {e}")
    
    def _detect_source_type(self, url: str) -> str:
        """Detect the type of source from URL"""
        domain = urlparse(url).netloc.lower()
        
        if 'facebook' in domain or 'fb.com' in domain:
            return 'facebook'
        elif 'zillow' in domain:
            return 'zillow'
        elif 'craigslist' in domain:
            return 'craigslist'
        elif 'apartments.com' in domain:
            return 'apartments_com'
        elif 'property' in domain or 'rental' in domain or 'leasing' in domain:
            return 'property_manager'
        else:
            return 'other'
    
    def normalize_html_text(self, html: str) -> str:
        """
        Normalize HTML content to clean text.
        
        Args:
            html: HTML content string
        
        Returns:
            Normalized text
        """
        soup = BeautifulSoup(html, 'lxml')
        
        # Remove script and style
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text
        text = soup.get_text()
        
        # Clean whitespace
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = ' '.join(chunk for chunk in chunks if chunk)
        
        return text
    
    def extract_address_from_text(self, text: str) -> Optional[str]:
        """
        Attempt to extract address from text using heuristics.
        
        Args:
            text: Text content
        
        Returns:
            Extracted address or None
        """
        # Common IV address patterns
        # Street names in IV
        iv_streets = [
            'del playa', 'sabado tarde', 'pasado', 'camino pescadero',
            'camino corto', 'trigo', 'abrego', 'seville', 'madrid',
            'cordoba', 'barcelona', 'sueno', 'el nido', 'camino del sur'
        ]
        
        # Look for street patterns
        address_patterns = [
            r'(\d+\s+(?:' + '|'.join(iv_streets) + r')\s+(?:street|st|ave|avenue|blvd|boulevard|drive|dr|road|rd))',
            r'(\d+\s+[a-z\s]+(?:street|st|ave|avenue|blvd|boulevard|drive|dr|road|rd))',
        ]
        
        for pattern in address_patterns:
            match = re.search(pattern, text.lower())
            if match:
                return match.group(1).strip()
        
        return None

