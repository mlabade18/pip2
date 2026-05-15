from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class Job(BaseModel):
    id: Optional[str] = Field(None, description="MongoDB ObjectId")
    job_title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    location: str = Field(..., description="Job location")
    salary: Optional[str] = Field(None, description="Salary information")
    job_description: Optional[str] = Field(None, description="Job description")
    job_url: str = Field(..., description="Job listing URL")
    source: str = Field(..., description="Source (RemoteOK or Indeed)")
    tags: List[str] = Field(default_factory=list, description="Job tags")
    created_at: Optional[datetime] = Field(None, description="Creation timestamp")
    updated_at: Optional[datetime] = Field(None, description="Last update timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "507f1f77bcf86cd799439011",
                "job_title": "Python Developer",
                "company": "Tech Corp",
                "location": "Remote",
                "salary": "$80,000 - $120,000",
                "job_url": "https://example.com/jobs/123",
                "source": "RemoteOK",
                "tags": ["python", "remote", "senior"]
            }
        }

class ScrapeRequest(BaseModel):
    source: str = Field(default="all", description="Source: 'all', 'remoteok', or 'indeed'")
    keyword: str = Field(default="Python", description="Search keyword for Indeed")
    
    class Config:
        json_schema_extra = {
            "example": {
                "source": "indeed",
                "keyword": "Python"
            }
        }

class HealthResponse(BaseModel):
    status: str = Field(..., description="Health status")
    timestamp: datetime = Field(..., description="Check timestamp")
    version: str = Field(default="1.0.0", description="API version")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "timestamp": "2024-01-15T10:30:00",
                "version": "1.0.0"
            }
        }
