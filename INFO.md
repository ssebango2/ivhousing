# IV Housing Platform - File Structure & Documentation

This document provides a high-level overview of all relevant files in the IV Housing Platform project.

## 📁 Project Structure

```
ucsbHousing/
├── backend/              # FastAPI backend application
├── frontend/             # React frontend application
├── README.md             # Main project documentation
├── QUICKSTART.md         # Quick start guide
├── SETUP.md              # Detailed setup instructions
├── TROUBLESHOOTING.md    # Troubleshooting guide
├── NEXT_STEPS.md         # Development roadmap
└── INFO.md               # This file - file structure documentation
```

---

## 🔧 Backend Files

### Core Application

#### `backend/app/main.py`
**Purpose**: FastAPI application entry point  
**Key Responsibilities**:
- Initializes FastAPI app with CORS middleware
- Creates database tables on startup
- Registers all API route handlers
- Provides health check endpoint

**Key Components**:
- FastAPI app instance
- CORS configuration for frontend
- Router registration (listings, admin, search, ingestion)

---

#### `backend/app/database.py`
**Purpose**: Database configuration and session management  
**Key Responsibilities**:
- SQLAlchemy engine and session factory setup
- Database connection management
- Base class for ORM models

**Key Components**:
- `engine`: SQLAlchemy database engine (SQLite for POC)
- `SessionLocal`: Database session factory
- `Base`: Declarative base for ORM models
- `get_db()`: Dependency injection for database sessions

---

### Database Models (`backend/app/models/`)

#### `backend/app/models/listing.py`
**Purpose**: Main listing database model  
**Key Fields**:
- Basic info: `id`, `source_url`, `source_type`, `raw_text`, `normalized_text`
- Location: `address`, `normalized_address`, `lat`, `lng`
- Attributes: `base_rent`, `bedrooms`, `bathrooms`
- Extracted data: `extracted_fields` (JSON with NLP results)
- Computed: `net_monthly_cost`, `estimated_utilities`
- Metadata: `created_at`, `updated_at`, `is_active`, `duplicate_of`

**Relationships**: One-to-many with `ExtractionLog` and `AdminCorrection`

---

#### `backend/app/models/extraction_log.py`
**Purpose**: Tracks NLP extraction results for auditability  
**Key Fields**:
- `listing_id`: Foreign key to listing
- `field_name`: Which field was extracted (e.g., "parking", "rent")
- `extracted_value`: The extracted value
- `confidence_score`: Confidence (0.0 to 1.0)
- `evidence_snippet`: Text snippet that supports extraction
- `model_version`: Version of extraction model used

**Purpose**: Provides transparency and traceability for all extractions

---

#### `backend/app/models/admin_correction.py`
**Purpose**: Tracks manual corrections made by admins  
**Key Fields**:
- `listing_id`: Foreign key to listing
- `field_name`: Field that was corrected
- `original_value`: Original extracted value
- `corrected_value`: Admin-corrected value
- `correction_reason`: Why correction was made
- `corrected_by`: Admin identifier

**Purpose**: Enables human-in-the-loop refinement and learning from corrections

---

### API Endpoints (`backend/app/api/`)

#### `backend/app/api/listings.py`
**Purpose**: CRUD operations for listings  
**Endpoints**:
- `POST /api/listings/` - Create new listing (with automatic NLP extraction)
- `GET /api/listings/` - List all active listings
- `GET /api/listings/{id}` - Get single listing by ID
- `DELETE /api/listings/{id}` - Soft delete listing

**Key Models**:
- `ListingCreate`: Input model for creating listings
- `ListingResponse`: Output model with datetime serialization

---

#### `backend/app/api/search.py`
**Purpose**: Search and filter listings  
**Endpoints**:
- `GET /api/search/` - Search with filters (rent, bedrooms, parking, etc.)
- `GET /api/search/map` - Get listings within map bounding box

**Filter Parameters**:
- Rent range (min/max)
- Net cost range
- Bedrooms/bathrooms
- Parking availability
- Laundry type

---

#### `backend/app/api/ingestion.py`
**Purpose**: Data ingestion from external sources  
**Endpoints**:
- `POST /api/ingestion/url` - Scrape and ingest from URL
- `POST /api/ingestion/text` - Ingest from raw text (manual input, PDFs, etc.)

**Features**:
- HTML parsing and text extraction
- Automatic address detection
- Source type detection

---

#### `backend/app/api/admin.py`
**Purpose**: Admin tools for data quality management  
**Endpoints**:
- `POST /api/admin/listings/{id}/correct` - Correct an extracted field
- `GET /api/admin/listings/{id}/extractions` - Get extraction logs
- `GET /api/admin/listings/{id}/corrections` - Get correction history
- `GET /api/admin/listings/low-confidence` - Find listings needing review

**Purpose**: Human-in-the-loop refinement of NLP extractions

---

### Services (`backend/app/services/`)

#### `backend/app/services/listing_service.py`
**Purpose**: Orchestrates listing creation with all processing steps  
**Key Responsibilities**:
- Coordinates NLP extraction
- Calculates net monthly cost
- Geocodes addresses
- Checks for duplicates
- Creates extraction logs

**Workflow**:
1. Normalize input text
2. Run NLP extraction
3. Geocode address
4. Calculate net cost
5. Create listing and logs
6. Check for duplicates

---

#### `backend/app/services/cost_model.py`
**Purpose**: Calculates true monthly cost  
**Key Features**:
- Net Cost = Base Rent + Parking Cost + Estimated Utilities
- IV-specific utility estimates (low/medium/high)
- Transparent cost breakdown
- Handles unknown utilities (estimates conservatively)

**Output**: Detailed breakdown showing each cost component

---

#### `backend/app/services/geocoding.py`
**Purpose**: Converts addresses to lat/lng coordinates  
**Key Features**:
- Uses Nominatim (OpenStreetMap) geocoding
- Address normalization for deduplication
- Handles IV-specific address patterns

**Note**: Can be upgraded to Google Maps API for production

---

#### `backend/app/services/deduplication.py`
**Purpose**: Detects duplicate listings  
**Detection Methods**:
- Address similarity (normalized)
- Price similarity (within tolerance)
- Future: Text embedding similarity

**Actions**: Marks duplicates and links to canonical listing

---

#### `backend/app/services/ingestion.py`
**Purpose**: Scrapes and processes listings from web sources  
**Key Features**:
- HTML parsing with BeautifulSoup
- Text extraction and normalization
- Source type detection (Facebook, Zillow, property managers, etc.)
- Address extraction heuristics

---

### NLP Engine (`backend/app/nlp/`)

#### `backend/app/nlp/extractor.py`
**Purpose**: Extracts structured attributes from unstructured text  
**Extraction Fields**:
- Rent (base monthly rent)
- Parking (availability, type, cost)
- Utilities (included/not included/partial)
- Laundry (in-unit/shared/none)
- Lease term (duration in months)
- Deposit (security deposit amount)
- Pet policy (allowed/not allowed)
- Bedrooms/bathrooms
- Availability date

**Method**: Regex-based pattern matching with:
- Confidence scores (0.0 to 1.0)
- Evidence snippets (supporting text)
- Source references (character positions)

**Extensibility**: Designed to be replaced with transformer models (BERT/GPT)

---

### Scripts (`backend/scripts/`)

#### `backend/scripts/seed_sample_data.py`
**Purpose**: Populates database with sample IV housing listings  
**Features**:
- 8 realistic sample listings
- Various source types (property manager, Facebook, Zillow)
- Different price ranges and configurations
- Tests NLP extraction on diverse inputs

**Usage**: `python scripts/seed_sample_data.py`

---

#### `backend/scripts/check_database.py`
**Purpose**: Diagnostic tool to check database status  
**Features**:
- Lists all listings in database
- Shows active vs total count
- Displays listing details
- Verifies database file location

**Usage**: `python scripts/check_database.py`

---

#### `backend/scripts/test_api.py`
**Purpose**: Tests API connectivity and functionality  
**Features**:
- Health check
- Listings retrieval test
- Connection error detection

**Usage**: `python scripts/test_api.py`

---

### Configuration Files

#### `backend/requirements.txt`
**Purpose**: Python dependencies  
**Key Packages**:
- `fastapi`, `uvicorn`: Web framework and ASGI server
- `sqlalchemy`: Database ORM
- `pydantic`: Data validation
- `beautifulsoup4`, `lxml`: HTML parsing
- `geopy`: Geocoding
- `requests`: HTTP client

**Note**: Updated for Python 3.13 compatibility

---

#### `backend/install_dependencies.sh` / `install_dependencies.bat`
**Purpose**: Automated dependency installation scripts  
**Features**:
- Checks for virtual environment
- Upgrades pip
- Installs all requirements
- Verifies installation

---

#### `backend/INSTALL.md`
**Purpose**: Detailed installation instructions  
**Contents**:
- Step-by-step setup
- Troubleshooting common issues
- Dependency explanations

---

## 🎨 Frontend Files

### Core Application

#### `frontend/src/index.js`
**Purpose**: React application entry point  
**Responsibilities**:
- Renders root App component
- Sets up React strict mode

---

#### `frontend/src/App.js`
**Purpose**: Main application component with routing  
**Features**:
- React Router setup
- Navigation bar
- Route definitions (Map, List, Detail, Admin)

**Routes**:
- `/` - Map view
- `/list` - List view
- `/listing/:id` - Listing detail
- `/admin` - Admin panel

---

#### `frontend/src/App.css`
**Purpose**: Global application styles  
**Key Styles**:
- Navigation bar
- Filter panel
- Listing cards
- Map container
- Admin panel

---

### Components (`frontend/src/components/`)

#### `frontend/src/components/MapView.js`
**Purpose**: Interactive map with listing markers  
**Features**:
- Leaflet map integration
- Listing markers with popups
- Bounds-based listing loading
- Filter integration
- Selected listing card overlay

**Key Libraries**: `react-leaflet`, `leaflet`

---

#### `frontend/src/components/ListingList.js`
**Purpose**: Filterable list view of all listings  
**Features**:
- Sidebar filters
- Listing cards
- Pagination support
- Empty state handling

---

#### `frontend/src/components/ListingDetail.js`
**Purpose**: Detailed view of a single listing  
**Features**:
- Full listing information
- Extracted fields with confidence scores
- Evidence snippets (expandable)
- Original text display
- Link to source

---

#### `frontend/src/components/ListingCard.js`
**Purpose**: Reusable listing card component  
**Features**:
- Compact listing display
- Price and net cost
- Bedrooms/bathrooms
- Confidence badges
- Click to view details

---

#### `frontend/src/components/FiltersPanel.js`
**Purpose**: Sidebar filter controls  
**Filters**:
- Base rent range
- Net cost range
- Bedrooms/bathrooms
- Parking requirement
- Laundry type
- Clear filters button

---

#### `frontend/src/components/AdminPanel.js`
**Purpose**: Admin interface for data quality  
**Features**:
- Low-confidence listing review
- Field correction form
- Correction history
- Extraction log viewing

---

### Services (`frontend/src/services/`)

#### `frontend/src/services/api.js`
**Purpose**: API client for backend communication  
**Exports**:
- `listingsAPI`: CRUD operations for listings
- `searchAPI`: Search and map queries
- `ingestionAPI`: Data ingestion
- `adminAPI`: Admin operations

**Configuration**: Base URL from environment or defaults to `localhost:8000`

---

### Configuration Files

#### `frontend/package.json`
**Purpose**: Node.js dependencies and scripts  
**Key Dependencies**:
- `react`, `react-dom`: UI framework
- `react-router-dom`: Routing
- `axios`: HTTP client
- `leaflet`, `react-leaflet`: Map library

**Scripts**:
- `npm start`: Development server
- `npm build`: Production build

---

#### `frontend/public/index.html`
**Purpose**: HTML template  
**Features**:
- Leaflet CSS import
- Root div for React
- Meta tags

---

## 📚 Documentation Files

### `README.md`
**Purpose**: Main project overview  
**Contents**:
- Project description
- Key features
- Architecture highlights
- Quick links to other docs

---

### `QUICKSTART.md`
**Purpose**: 5-minute setup guide  
**Contents**:
- Backend setup
- Frontend setup
- Sample data seeding
- Quick test commands

---

### `SETUP.md`
**Purpose**: Detailed setup and configuration  
**Contents**:
- Prerequisites
- Step-by-step installation
- Configuration options
- API endpoint documentation
- Architecture details

---

### `TROUBLESHOOTING.md`
**Purpose**: Common issues and solutions  
**Contents**:
- No listings showing
- Backend connection issues
- Database problems
- Dependency errors
- Diagnostic commands

---

### `NEXT_STEPS.md`
**Purpose**: Development roadmap  
**Contents**:
- Immediate next steps
- Short-term enhancements
- Medium-term features
- Production readiness checklist
- Future ideas

---

### `INFO.md` (This File)
**Purpose**: File structure and component documentation  
**Contents**:
- High-level file descriptions
- Key responsibilities
- Component relationships

---

## 🔄 Data Flow

### Listing Creation Flow
1. **Ingestion** (`ingestion.py`) → Scrapes/parses source
2. **Listing Service** (`listing_service.py`) → Orchestrates processing
3. **NLP Extraction** (`extractor.py`) → Extracts structured fields
4. **Geocoding** (`geocoding.py`) → Gets coordinates
5. **Cost Model** (`cost_model.py`) → Calculates net cost
6. **Database** (`listing.py`) → Saves listing
7. **Extraction Logs** (`extraction_log.py`) → Records extractions

### Search Flow
1. **Frontend** (`MapView.js` / `ListingList.js`) → User applies filters
2. **API Client** (`api.js`) → Sends request
3. **Search API** (`search.py`) → Queries database
4. **Response** → Filtered listings returned
5. **Display** → Map markers or list items rendered

### Admin Correction Flow
1. **Admin Panel** (`AdminPanel.js`) → Reviews low-confidence listings
2. **Correction API** (`admin.py`) → Saves correction
3. **Database** → Updates listing and creates correction record
4. **Cost Recalculation** → Updates net cost if needed

---

## 🗄️ Database Schema

### Tables
- **listings**: Main housing listings
- **extraction_logs**: NLP extraction audit trail
- **admin_corrections**: Manual correction history

### Key Relationships
- `listing.id` → `extraction_log.listing_id` (one-to-many)
- `listing.id` → `admin_correction.listing_id` (one-to-many)
- `listing.duplicate_of` → `listing.id` (self-referential)

---

## 🔐 Key Design Principles

1. **Transparency**: Every extraction includes evidence and confidence
2. **Traceability**: All extractions and corrections are logged
3. **Extensibility**: NLP engine can be swapped for better models
4. **Human-in-the-loop**: Admin tools for continuous improvement
5. **Student-first**: Net cost modeling for true comparison

---

## 🚀 Extension Points

### Easy to Extend
- **NLP Patterns**: Add regex patterns in `extractor.py`
- **Filters**: Add new filter parameters in `search.py`
- **Fields**: Add new extracted fields in models and extractor
- **Sources**: Add new ingestion sources in `ingestion.py`

### Requires More Work
- **Transformer Models**: Replace regex with BERT/GPT in `extractor.py`
- **Database**: Migrate from SQLite to PostgreSQL
- **Authentication**: Add user accounts and authorization
- **Real-time**: Add WebSocket support for live updates

---

## 📝 Notes

- **POC Focus**: This is a proof of concept emphasizing correctness over speed
- **Python 3.13**: Updated dependencies for Python 3.13 compatibility
- **SQLite**: Using SQLite for POC; easily upgradeable to PostgreSQL
- **Open Source Geocoding**: Using Nominatim; can upgrade to Google Maps API

---

For more details on any component, see the inline code comments or refer to the specific documentation files.

