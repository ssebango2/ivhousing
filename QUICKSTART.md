# Quick Start Guide

Get the IV Housing Platform running in 5 minutes!

## 1. Backend Setup (Terminal 1)

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend will run at `http://localhost:8000`
API docs at `http://localhost:8000/docs`

## 2. Frontend Setup (Terminal 2)

```bash
cd frontend
npm install
npm start
```

Frontend will run at `http://localhost:3000`

## 3. Seed Sample Data (Terminal 1, new tab)

```bash
cd backend
source venv/bin/activate  # Windows: venv\Scripts\activate
python scripts/seed_sample_data.py
```

## 4. Explore!

- **Map View**: `http://localhost:3000` - Interactive map with listings
- **List View**: `http://localhost:3000/list` - Filterable list of all listings
- **Admin Panel**: `http://localhost:3000/admin` - Review and correct extractions
- **API Docs**: `http://localhost:8000/docs` - Interactive API documentation

## Test the API

```bash
# Get all listings
curl http://localhost:8000/api/listings/

# Search listings
curl "http://localhost:8000/api/search/?min_rent=2000&max_rent=3500&bedrooms=2"

# Add a new listing
curl -X POST "http://localhost:8000/api/ingestion/text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "2BR apartment, $3000/month, street parking, utilities not included",
    "address": "1234 Del Playa Street, Isla Vista, CA",
    "source_type": "manual"
  }'
```

## Features to Try

1. **Map View**: Pan and zoom to see listings on the map
2. **Filters**: Use the sidebar to filter by rent, bedrooms, parking, etc.
3. **Listing Details**: Click on a listing to see extracted information with confidence scores
4. **Admin Panel**: Review low-confidence extractions and make corrections
5. **Search API**: Try different filter combinations via the API

## Troubleshooting

- **Port already in use**: Change ports in `uvicorn` (--port) or React (PORT=3001 npm start)
- **Database errors**: Delete `backend/iv_housing.db` and restart
- **Geocoding slow**: Normal for free Nominatim service; use Google Maps API for production

Happy house hunting! 🏠

