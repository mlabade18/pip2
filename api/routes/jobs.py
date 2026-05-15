from fastapi import APIRouter, HTTPException, Query
from bson import ObjectId
from typing import List
from datetime import datetime
from models import Job
from db import db_manager
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["jobs"])

@router.get("/jobs", response_model=List[Job])
async def get_jobs(
    keyword: str = Query(None, description="Search by job title"),
    location: str = Query(None, description="Filter by location"),
    source: str = Query(None, description="Filter by source (RemoteOK, Indeed)"),
    limit: int = Query(100, ge=1, le=500, description="Max results")
):
    """Get jobs with optional filters"""
    try:
        if db_manager.jobs_collection is None:
            raise HTTPException(status_code=503, detail="Database not initialized")
        
        query = {}
        if keyword:
            query["job_title"] = {"$regex": keyword, "$options": "i"}
        if location:
            query["location"] = {"$regex": location, "$options": "i"}
        if source:
            query["source"] = source
        
        jobs = list(db_manager.jobs_collection.find(query).limit(limit))
        
        for job in jobs:
            job["id"] = str(job["_id"])
            del job["_id"]
        
        logger.info(f"Retrieved {len(jobs)} jobs")
        return jobs
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving jobs: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/jobs/{job_id}", response_model=Job)
async def get_job_by_id(job_id: str):
    """Get specific job by ID"""
    try:
        if db_manager.jobs_collection is None:
            raise HTTPException(status_code=503, detail="Database not initialized")
        
        try:
            obj_id = ObjectId(job_id)
        except:
            raise HTTPException(status_code=400, detail="Invalid job ID format")
        
        job = db_manager.jobs_collection.find_one({"_id": obj_id})
        
        if not job:
            raise HTTPException(status_code=404, detail="Job not found")
        
        job["id"] = str(job["_id"])
        del job["_id"]
        
        return job
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving job: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/stats")
async def get_stats():
    """Get scraping statistics"""
    try:
        if db_manager.jobs_collection is None:
            raise HTTPException(status_code=503, detail="Database not initialized")
        
        total_jobs = db_manager.jobs_collection.count_documents({})
        sources = db_manager.jobs_collection.distinct("source")
        
        source_counts = {}
        for source in sources:
            source_counts[source] = db_manager.jobs_collection.count_documents({"source": source})
        
        logger.info(f"Fetched stats: total={total_jobs}")
        
        return {
            "total_jobs": total_jobs,
            "sources": sources,
            "source_counts": source_counts,
            "timestamp": datetime.utcnow()
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting stats: {str(e)}")
        raise HTTPException(status_code=500, detail="Internal server error")