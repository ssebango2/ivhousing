"""
Diagnostic script to check database status
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal, engine, Base
from app.models.listing import Listing

def check_database():
    """Check database status and list all listings"""
    # Ensure tables exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Count listings
        total_count = db.query(Listing).count()
        active_count = db.query(Listing).filter(Listing.is_active == 1).count()
        
        print(f"Database Status:")
        print(f"  Total listings: {total_count}")
        print(f"  Active listings: {active_count}")
        print()
        
        if total_count == 0:
            print("⚠️  No listings found in database!")
            print("   Run: python scripts/seed_sample_data.py")
        else:
            print("Listings in database:")
            listings = db.query(Listing).filter(Listing.is_active == 1).all()
            for listing in listings:
                print(f"  - ID {listing.id}: {listing.address or 'No address'}")
                print(f"    Rent: ${listing.base_rent or 'N/A'}, Net: ${listing.net_monthly_cost or 'N/A'}")
                print(f"    Bedrooms: {listing.bedrooms or 'N/A'}, Bathrooms: {listing.bathrooms or 'N/A'}")
                print()
        
        # Check database file location
        db_path = engine.url.database
        if db_path and os.path.exists(db_path):
            print(f"✓ Database file exists: {os.path.abspath(db_path)}")
        elif db_path:
            print(f"⚠️  Database file not found: {os.path.abspath(db_path)}")
        else:
            print("⚠️  Using in-memory database")
            
    except Exception as e:
        print(f"✗ Error checking database: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    check_database()

