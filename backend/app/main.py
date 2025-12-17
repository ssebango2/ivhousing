"""
IV Housing Platform - FastAPI Application
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.database import engine, Base
from app.api import listings, admin, search, ingestion

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="IV Housing Platform API",
    description="Centralized housing intelligence platform for UCSB students",
    version="0.1.0"
)

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(listings.router, prefix="/api/listings", tags=["listings"])
app.include_router(admin.router, prefix="/api/admin", tags=["admin"])
app.include_router(search.router, prefix="/api/search", tags=["search"])
app.include_router(ingestion.router, prefix="/api/ingestion", tags=["ingestion"])


@app.get("/")
async def root():
    return {
        "message": "IV Housing Platform API",
        "version": "0.1.0",
        "docs": "/docs"
    }


@app.get("/api/health")
async def health():
    return {"status": "healthy"}

