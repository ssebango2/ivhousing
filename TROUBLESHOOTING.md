# Troubleshooting Guide

## No Listings Showing

If you're not seeing any listings, follow these steps:

### 1. Check if Backend is Running

The backend server must be running for the frontend to work. Check:

```bash
# In the backend directory
cd backend
source venv/bin/activate  # or venv\Scripts\activate on Windows
uvicorn app.main:app --reload
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### 2. Verify Listings in Database

```bash
cd backend
source venv/bin/activate
python scripts/check_database.py
```

This will show you:
- How many listings are in the database
- Details of each listing
- Database file location

### 3. Seed Sample Data (if needed)

If the database is empty:

```bash
cd backend
source venv/bin/activate
python scripts/seed_sample_data.py
```

You should see:
```
✓ Created listing 1: ...
✓ Created listing 2: ...
...
✓ Seeded 8 sample listings
```

### 4. Test API Connection

```bash
cd backend
source venv/bin/activate
python scripts/test_api.py
```

Or manually:
```bash
curl http://localhost:8000/api/listings/
```

### 5. Check Frontend Connection

Make sure the frontend is connecting to the right API URL:

1. Check `frontend/src/services/api.js` - should have:
   ```javascript
   const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
   ```

2. Check browser console (F12) for errors:
   - CORS errors → Backend CORS settings
   - Connection refused → Backend not running
   - 404 errors → Wrong API URL

### 6. Common Issues

#### Backend not starting
- **Port 8000 in use**: Change port with `uvicorn app.main:app --reload --port 8001`
- **Missing dependencies**: Run `pip install -r requirements.txt`
- **Database locked**: Close other connections, delete `iv_housing.db` and restart

#### Frontend not connecting
- **CORS errors**: Backend CORS is configured for `localhost:3000` and `localhost:5173`
- **Wrong API URL**: Check `frontend/src/services/api.js`
- **Backend not running**: Start backend first

#### Database empty after seeding
- **Check for errors**: The seed script prints errors if any
- **Database location**: Check `backend/iv_housing.db` exists
- **Run check script**: `python scripts/check_database.py`

#### Listings not showing on map
- **No coordinates**: Some listings might not have lat/lng if geocoding failed
- **Map bounds**: Pan/zoom the map to see listings
- **Filters too strict**: Clear all filters

### 7. Quick Diagnostic Commands

```bash
# Check database
cd backend && python scripts/check_database.py

# Test API
cd backend && python scripts/test_api.py

# Check backend logs
# Look for errors in the terminal where uvicorn is running

# Check frontend console
# Open browser DevTools (F12) and check Console tab
```

### 8. Reset Everything

If nothing works, reset:

```bash
# Stop all servers (Ctrl+C)

# Delete database
cd backend
rm iv_housing.db  # or del iv_housing.db on Windows

# Restart backend (creates new database)
uvicorn app.main:app --reload

# In another terminal, seed data
cd backend
source venv/bin/activate
python scripts/seed_sample_data.py

# Restart frontend
cd frontend
npm start
```

## Still Having Issues?

1. Check all three processes are running:
   - Backend (uvicorn)
   - Frontend (npm start)
   - Database (created automatically)

2. Verify ports:
   - Backend: http://localhost:8000
   - Frontend: http://localhost:3000

3. Check browser console for JavaScript errors

4. Check backend terminal for Python errors

5. Verify database file exists: `backend/iv_housing.db`

