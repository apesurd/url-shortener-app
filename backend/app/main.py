from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from contextlib import asynccontextmanager
from bson import ObjectId

from app.core.config import settings
from app.core.database import connect_to_mongo, close_mongo_connection
from app.api.v1.router import api_router
from app.services.url_service import UrlService


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()


app = FastAPI(
    title="URL Shortener API",
    description="Multi-tenant URL shortening service",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_HOSTS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api_router, prefix="/api/v1")


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/")
async def root():
    return {"message": "URL Shortener API"}


@app.get("/{short_code}")
async def redirect_to_url(short_code: str, request: Request):
    """Redirect short URL to original URL"""
    url_service = UrlService()
    
    # For now, we'll need to handle organization isolation differently for public redirects
    # In a real app, you'd extract organization from domain or other means
    # For demo purposes, we'll search across all organizations
    from app.core.database import get_database
    db = await get_database()
    
    url_doc = await db.urls.find_one({
        "short_code": short_code,
        "is_active": True
    })
    
    if not url_doc:
        raise HTTPException(status_code=404, detail="URL not found")
    
    # Check if expired
    from datetime import datetime
    if url_doc.get("expires_at") and url_doc["expires_at"] < datetime.utcnow():
        raise HTTPException(status_code=404, detail="URL has expired")
    
    # Record click
    await url_service.record_click(
        str(url_doc["_id"]),
        str(url_doc["organization_id"]),
        request.client.host if request.client else None,
        request.headers.get("user-agent"),
        request.headers.get("referer")
    )
    
    return RedirectResponse(url=url_doc["original_url"], status_code=301)