"""
Test script to verify API is working
"""
import requests
import sys

API_BASE = "http://localhost:8000"

def test_api():
    """Test if the API is accessible and returning listings"""
    print("Testing IV Housing Platform API...")
    print()
    
    # Test 1: Health check
    try:
        response = requests.get(f"{API_BASE}/api/health", timeout=5)
        if response.status_code == 200:
            print("✓ API is running")
        else:
            print(f"✗ API returned status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("✗ Cannot connect to API")
        print("  Make sure the backend server is running:")
        print("  cd backend && uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print(f"✗ Error connecting to API: {e}")
        return False
    
    # Test 2: Get listings
    try:
        response = requests.get(f"{API_BASE}/api/listings/", timeout=5)
        if response.status_code == 200:
            listings = response.json()
            print(f"✓ Found {len(listings)} listings via API")
            if len(listings) == 0:
                print("  ⚠️  No listings returned - run seed script:")
                print("  python scripts/seed_sample_data.py")
            else:
                print(f"  Sample listing: {listings[0].get('address', 'N/A')}")
            return True
        else:
            print(f"✗ API returned status {response.status_code}")
            return False
    except Exception as e:
        print(f"✗ Error fetching listings: {e}")
        return False

if __name__ == "__main__":
    success = test_api()
    sys.exit(0 if success else 1)

