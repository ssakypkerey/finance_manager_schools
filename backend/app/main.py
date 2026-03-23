import logging
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.config import settings
from app.routes import api

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    description="School Finance Dashboard API",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(api.router)


# Serve frontend static files
frontend_dir = Path(__file__).parent.parent.parent / "frontend"
frontend_index = frontend_dir / "index.html"

@app.get("/", include_in_schema=False)
async def root():
    if frontend_index.exists():
        return FileResponse(str(frontend_index))
    return {
        "message": "School Finance Dashboard API",
        "version": "1.0.0",
        "api_docs": "/docs",
    }


@app.get("/health", tags=["health"])
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": settings.app_name}


@app.on_event("startup")
async def startup_event():
    logger.info(f"Starting {settings.app_name}")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info(f"Shutting down {settings.app_name}")
