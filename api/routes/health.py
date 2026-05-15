from fastapi import APIRouter, HTTPException
from datetime import datetime
import logging
from db import db_manager

logger = logging.getLogger(__name__)

router = APIRouter(tags=["health"])

@router.get("/health")
async def health_check():
    """Health check endpoint - used by Kubernetes liveness probes"""
    try:
        if not db_manager.is_connected():
            raise HTTPException(status_code=503, detail="Database not connected")
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow(),
            "version": "1.0.0"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service unavailable")

@router.get("/api/v1/health")
async def health_check_v1():
    """Health check endpoint - API v1 versioned"""
    try:
        if not db_manager.is_connected():
            raise HTTPException(status_code=503, detail="Database not connected")
        
        return {
            "status": "healthy",
            "timestamp": datetime.utcnow(),
            "version": "1.0.0"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Health check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Service unavailable")

@router.get("/ready")
async def readiness_check():
    """Readiness check endpoint - used by Kubernetes readiness probes"""
    try:
        if not db_manager.is_connected():
            raise HTTPException(status_code=503, detail="Database not ready")
        
        return {
            "status": "ready",
            "timestamp": datetime.utcnow(),
            "version": "1.0.0"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Not ready")

@router.get("/api/v1/ready")
async def readiness_check_v1():
    """Readiness check endpoint - API v1 versioned"""
    try:
        if not db_manager.is_connected():
            raise HTTPException(status_code=503, detail="Database not ready")
        
        return {
            "status": "ready",
            "timestamp": datetime.utcnow(),
            "version": "1.0.0"
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Readiness check failed: {str(e)}")
        raise HTTPException(status_code=503, detail="Not ready")
