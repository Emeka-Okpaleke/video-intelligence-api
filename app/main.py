"""
Video Intelligence API - Main Application

A FastAPI application for video analysis with YOLO-based people detection.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.api.routes import upload, process, analytics
from app.models.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup: Initialize database
    print("Initializing database...")
    init_db()
    print("Database initialized!")
    yield
    # Shutdown: Cleanup if needed
    print("Shutting down...")


# Create FastAPI application
app = FastAPI(
    title="Video Intelligence API",
    description="""
    AI-powered video analysis API with YOLO-based people detection.
    
    ## Features
    - Upload videos for processing
    - Detect people using YOLOv8
    - Generate annotated preview videos
    - Retrieve detection analytics
    
    ## Workflow
    1. Upload a video via `POST /videos/upload`
    2. Start processing via `POST /videos/{video_id}/process`
    3. Check status via `GET /videos/{video_id}/info`
    4. Get analytics via `GET /analytics/videos/{video_id}`
    5. Download processed video via `GET /videos/{video_id}/download`
    """,
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router)
app.include_router(process.router)
app.include_router(analytics.router)


# =============================================================================
# Health & Info Endpoints
# =============================================================================

@app.get("/", tags=["info"])
def root():
    """Root endpoint with API information."""
    return {
        "message": "Welcome to Video Intelligence API",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "upload": "POST /videos/upload",
            "process": "POST /videos/{video_id}/process",
            "status": "GET /videos/{video_id}/info",
            "analytics": "GET /analytics/videos/{video_id}",
            "download": "GET /videos/{video_id}/download",
            "summary": "GET /analytics/summary"
        }
    }


@app.get("/health", tags=["info"])
def health_check():
    """Health check for monitoring systems."""
    return {"status": "healthy", "version": "1.0.0"}
