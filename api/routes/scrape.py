from fastapi import APIRouter, BackgroundTasks, HTTPException
from datetime import datetime
from models import ScrapeRequest
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["scrape"])

# Simple in-memory task tracker
scrape_tasks = {}

@router.post("/scrape")
async def trigger_scrape(request: ScrapeRequest, background_tasks: BackgroundTasks):
    """
    Trigger manual scraping
    
    **Request Body:**
    - `source`: "all" (default), "remoteok", or "indeed"
    - `keyword`: Search keyword for Indeed (default: "Python")
    
    **Response:**
    Returns task ID for tracking status
    
    **Note:** This endpoint logs the request. Actual scraping is done by scraper pods.
    """
    try:
        task_id = str(datetime.utcnow().timestamp())
        
        logger.info(f"Manual scrape triggered - Task ID: {task_id}, Source: {request.source}")
        
        scrape_tasks[task_id] = {
            "status": "requested",
            "source": request.source,
            "keyword": request.keyword,
            "created_at": datetime.utcnow(),
            "message": "Scraper pods will pick up this request"
        }
        
        return {
            "task_id": task_id,
            "status": "requested",
            "source": request.source,
            "keyword": request.keyword,
            "message": "Scraping request logged. Scraper pods will execute.",
            "timestamp": datetime.utcnow()
        }
    
    except Exception as e:
        logger.error(f"Error logging scrape request: {str(e)}")
        raise HTTPException(status_code=500, detail="Failed to log scrape request")

@router.get("/scrape/status/{task_id}")
async def get_scrape_status(task_id: str):
    """Get status of a scraping task"""
    if task_id not in scrape_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return scrape_tasks[task_id]

@router.get("/scrape/tasks")
async def list_scrape_tasks():
    """List all scraping tasks"""
    return {
        "tasks": scrape_tasks,
        "count": len(scrape_tasks)
    }
