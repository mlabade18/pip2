from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
import logging
from db import db_manager
from routes import jobs_router, health_router, scrape_router

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifespan context manager for startup and shutdown"""
    # Startup
    try:
        if not db_manager.connect(mongo_url):
            logger.error("Failed to connect to database during startup")
        else:
            db_manager.create_indexes()
    except Exception as e:
        logger.error(f"❌ Error during startup: {str(e)}", exc_info=True)
    
    yield
    
    # Shutdown
    try:
        db_manager.close()
    except Exception as e:
        logger.error(f"❌ Error during shutdown: {str(e)}")

# Initialize FastAPI app with lifespan
app = FastAPI(
    title="Job Scraper API",
    description="Scalable job scraping platform with Kubernetes support",
    version="1.0.0",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
    openapi_url="/api/openapi.json",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health_router)
app.include_router(jobs_router)
app.include_router(scrape_router)

@app.get("/")
async def root():
    """Root endpoint - API information"""
    return {
        "name": "Job Scraper API",
        "version": "1.0.0",
        "docs": "/api/docs",
        "status": "running"
    }

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("API_PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
