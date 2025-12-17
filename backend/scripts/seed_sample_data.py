"""
Seed sample data for IV Housing Platform POC
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine, Base
from app.services.listing_service import ListingService

# Ensure database tables exist
Base.metadata.create_all(bind=engine)

# Sample listings with realistic IV housing descriptions
SAMPLE_LISTINGS = [
    {
        "source_type": "property_manager",
        "raw_text": """
        2 Bedroom / 1 Bathroom Apartment for Rent
        Located on Del Playa Street, Isla Vista
        
        Rent: $3,200 per month
        Security Deposit: $3,200
        Available: September 1, 2024
        Lease Term: 12 months
        
        Features:
        - Ocean view from living room
        - Street parking available
        - Shared laundry facilities on-site
        - Utilities not included (water, electric, gas, internet)
        - No pets allowed
        
        Walking distance to UCSB campus and beach.
        """,
        "address": "6542 Del Playa Street, Isla Vista, CA"
    },
    {
        "source_type": "facebook",
        "raw_text": """
        Looking for a roommate! 3BR/2BA house on Sabado Tarde
        
        Your share: $1,100/month
        Total rent: $3,300/month
        Deposit: $1,100
        
        Available immediately!
        
        Parking: One assigned parking spot included
        Laundry: In-unit washer and dryer
        Utilities: Included in rent (water, electric, internet)
        Pets: Small pets okay with deposit
        
        Great location, close to campus and IV downtown.
        """,
        "address": "6789 Sabado Tarde Road, Isla Vista, CA"
    },
    {
        "source_type": "property_manager",
        "raw_text": """
        Studio Apartment - Isla Vista
        
        Rent: $1,800/month
        Deposit: $1,800
        Lease: 12 month minimum
        
        Features:
        - Fully furnished
        - Parking: Street parking only (no assigned spots)
        - Laundry: Shared laundry room in building
        - Utilities: Water included, tenant pays electric and internet
        - Pet Policy: No pets
        
        Available starting August 15, 2024
        """,
        "address": "1234 Trigo Road, Isla Vista, CA"
    },
    {
        "source_type": "zillow",
        "raw_text": """
        4 Bedroom / 2.5 Bathroom House
        
        $4,500/month
        Security Deposit: $4,500
        Available: September 1, 2024
        Lease Term: 12 months
        
        Property Details:
        - 4 bedrooms, 2.5 bathrooms
        - Garage parking for 2 cars
        - In-unit laundry (washer/dryer)
        - Utilities: Tenant responsible for all utilities
        - Pet friendly (dogs and cats allowed with pet deposit)
        
        Located on Camino Pescadero, quiet street, great for students.
        """,
        "address": "4567 Camino Pescadero, Isla Vista, CA"
    },
    {
        "source_type": "facebook",
        "raw_text": """
        Sublet available! 1BR in 2BR apartment
        
        $1,400/month (your portion)
        Available now through June 2025
        
        Parking: Street parking, no permit needed
        Laundry: Shared with building
        Utilities: Split between roommates (usually $50-80/month each)
        Pets: No pets
        
        Great roommate, clean, quiet. Close to campus.
        """,
        "address": "7890 Abrego Road, Isla Vista, CA"
    },
    {
        "source_type": "property_manager",
        "raw_text": """
        Luxury 2BR/2BA Condo - Isla Vista
        
        Monthly Rent: $3,800
        Security Deposit: $3,800
        Available: August 1, 2024
        Minimum Lease: 12 months
        
        Amenities:
        - Covered parking space included
        - In-unit washer and dryer
        - All utilities included (water, sewer, trash, electric, gas, internet)
        - Pet friendly (cats and small dogs)
        - Modern appliances
        - Balcony with ocean view
        
        Premium location on Del Playa.
        """,
        "address": "3210 Del Playa Street, Isla Vista, CA"
    },
    {
        "source_type": "craigslist",
        "raw_text": """
        3 Bedroom / 1 Bathroom House
        
        Rent: $3,000/month
        Deposit: $3,000
        Available: September 1, 2024
        
        Parking: Street parking only
        Laundry: No laundry on-site (laundromat nearby)
        Utilities: Not included - tenant pays all
        Pets: No pets allowed
        
        Older house, good condition, great for students.
        """,
        "address": "5678 Pasado Road, Isla Vista, CA"
    },
    {
        "source_type": "property_manager",
        "raw_text": """
        1 Bedroom / 1 Bathroom Apartment
        
        $2,200/month
        Security Deposit: $2,200
        Lease: 12 months
        Available: August 15, 2024
        
        Features:
        - Assigned parking spot
        - Shared laundry facilities
        - Utilities: Water and trash included, tenant pays electric, gas, internet
        - Pet Policy: No pets
        
        Quiet building, well-maintained.
        """,
        "address": "2345 Camino Corto, Isla Vista, CA"
    }
]


def seed_database():
    """Seed the database with sample listings"""
    db = SessionLocal()
    listing_service = ListingService()
    
    print("Seeding sample data...")
    
    for i, listing_data in enumerate(SAMPLE_LISTINGS, 1):
        try:
            listing = listing_service.create_listing(
                db=db,
                source_url=f"https://example.com/listing/{i}",
                source_type=listing_data["source_type"],
                raw_text=listing_data["raw_text"],
                address=listing_data["address"]
            )
            print(f"✓ Created listing {i}: {listing.address} (ID: {listing.id})")
        except Exception as e:
            print(f"✗ Error creating listing {i}: {e}")
    
    print(f"\n✓ Seeded {len(SAMPLE_LISTINGS)} sample listings")
    print("Sample data seeding complete!")


if __name__ == "__main__":
    seed_database()

