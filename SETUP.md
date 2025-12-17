# IV Housing Platform - Setup Guide

## Prerequisites

- Python 3.8+
- Node.js 16+ and npm
- Git

## Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables (optional):**
   ```bash
   cp .env.example .env
   # Edit .env if needed
   ```

5. **Run database migrations (creates tables):**
   ```bash
   # Tables are created automatically on first run
   python -m app.main
   ```

6. **Start the backend server:**
   ```bash
   uvicorn app.main:app --reload
   ```
   
   The API will be available at `http://localhost:8000`
   API documentation at `http://localhost:8000/docs`

7. **Seed sample data (optional):**
   ```bash
   python scripts/seed_sample_data.py
   ```

## Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start the development server:**
   ```bash
   npm start
   ```
   
   The frontend will be available at `http://localhost:3000`

## Usage

### Adding Listings

#### Via API (Manual Text Input):
```bash
curl -X POST "http://localhost:8000/api/ingestion/text" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "2BR/1BA apartment, $3200/month, street parking, utilities not included",
    "address": "1234 Del Playa Street, Isla Vista, CA",
    "source_type": "manual"
  }'
```

#### Via API (From URL):
```bash
curl -X POST "http://localhost:8000/api/ingestion/url" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/listing",
    "address": "1234 Del Playa Street, Isla Vista, CA"
  }'
```

### Searching Listings

Visit `http://localhost:3000` and use the map view or list view to browse listings.

Use filters to search by:
- Rent range
- Net cost range
- Bedrooms/bathrooms
- Parking availability
- Laundry type

### Admin Panel

Visit `http://localhost:3000/admin` to:
- Review listings with low confidence extractions
- Correct extracted field values
- View extraction logs and evidence

## API Endpoints

### Listings
- `GET /api/listings/` - List all listings
- `GET /api/listings/{id}` - Get single listing
- `POST /api/listings/` - Create listing
- `DELETE /api/listings/{id}` - Delete listing

### Search
- `GET /api/search/` - Search with filters
- `GET /api/search/map` - Get listings in map bounds

### Ingestion
- `POST /api/ingestion/text` - Ingest from text
- `POST /api/ingestion/url` - Ingest from URL

### Admin
- `POST /api/admin/listings/{id}/correct` - Correct field
- `GET /api/admin/listings/{id}/extractions` - Get extraction logs
- `GET /api/admin/listings/low-confidence` - Get low confidence listings

## Architecture

### Backend
- **FastAPI**: REST API framework
- **SQLAlchemy**: ORM and database management
- **SQLite**: Database (POC), can be upgraded to PostgreSQL
- **BeautifulSoup**: HTML parsing
- **Geopy**: Geocoding addresses

### Frontend
- **React**: UI framework
- **React Router**: Navigation
- **Leaflet**: Map visualization
- **Axios**: API client

### NLP Extraction
- Regex-based pattern matching for structured extraction
- Extracts: rent, parking, utilities, laundry, lease term, deposit, pet policy, bedrooms, bathrooms, availability
- Each extraction includes confidence score and evidence snippet

### Cost Modeling
- Calculates net monthly cost = base rent + parking + estimated utilities
- Transparent breakdown shown to users
- IV-specific utility estimates

## Next Steps

1. **Improve NLP Extraction:**
   - Add transformer models (BERT, GPT) for better extraction
   - Train on labeled IV housing data
   - Improve confidence calibration

2. **Enhanced Deduplication:**
   - Text embedding similarity (sentence transformers)
   - Image comparison for listings with photos
   - Cross-source matching

3. **Production Readiness:**
   - Upgrade to PostgreSQL
   - Add authentication/authorization
   - Rate limiting and caching
   - Monitoring and logging
   - CI/CD pipeline

4. **Features:**
   - Saved searches and alerts
   - Price trend analytics
   - Lease quality scoring
   - Commute optimization
   - Integration with UCSB resources

## Troubleshooting

### Backend won't start
- Check Python version: `python --version` (should be 3.8+)
- Ensure virtual environment is activated
- Check if port 8000 is already in use

### Frontend won't start
- Check Node.js version: `node --version` (should be 16+)
- Delete `node_modules` and run `npm install` again
- Check if port 3000 is already in use

### Database errors
- Delete `iv_housing.db` and restart the backend (tables will be recreated)
- Check database permissions

### Geocoding not working
- Nominatim (OpenStreetMap) has rate limits
- For production, use Google Maps Geocoding API or similar
- Add API key to `.env` file

## License

This is a proof of concept project for educational purposes.

