from pymongo import MongoClient
from pymongo.errors import DuplicateKeyError, ServerSelectionTimeoutError
import os
from datetime import datetime
from typing import Dict, List, Optional
import time

class Database:
    def __init__(self):
        # Use localhost for local testing, host.docker.internal for Docker
        mongo_url = os.getenv("MONGO_URL", "mongodb://localhost:27017")
        
        # Handle host.docker.internal on macOS
        if "host.docker.internal" in mongo_url and os.getenv("RUN_ENV") != "docker":
            mongo_url = mongo_url.replace("host.docker.internal", "localhost")
        
        # Retry connection logic
        self.client = self._connect(mongo_url, retries=5)
        if not self.client:
            raise RuntimeError("Failed to connect to MongoDB")
        
        self.db = self.client["job_scraper"]
        self.jobs_collection = self.db["jobs"]
        self._create_indexes()
    
    def _connect(self, mongo_url: str, retries: int = 5):
        """Connect to MongoDB with retry logic"""
        for attempt in range(retries):
            try:
                print(f"Connecting to MongoDB (attempt {attempt + 1}/{retries})...")
                client = MongoClient(mongo_url, serverSelectionTimeoutMS=5000)
                client.admin.command("ping")
                print(f"✅ Connected to MongoDB at {mongo_url}")
                return client
            except (ServerSelectionTimeoutError, Exception) as e:
                print(f"Connection attempt {attempt + 1} failed: {str(e)}")
                if attempt < retries - 1:
                    wait_time = 2 ** attempt
                    print(f"Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    print("❌ Failed to connect after all retries")
                    return None
    
    def _create_indexes(self):
        """Create indexes for better query performance"""
        try:
            self.jobs_collection.create_index([("job_title", 1), ("location", 1)])
            self.jobs_collection.create_index([("job_url", 1)], unique=True)
            self.jobs_collection.create_index([("created_at", -1)])
            print("✅ Database indexes created")
        except Exception as e:
            print(f"⚠️  Error creating indexes: {str(e)}")
    
    def insert_job(self, job_data: Dict) -> bool:
        """Insert a job if it doesn't already exist"""
        try:
            job_data["created_at"] = datetime.utcnow()
            job_data["updated_at"] = datetime.utcnow()
            self.jobs_collection.insert_one(job_data)
            return True
        except DuplicateKeyError:
            # Job already exists, update it
            self.jobs_collection.update_one(
                {"job_url": job_data["job_url"]},
                {"$set": {"updated_at": datetime.utcnow()}}
            )
            return False
    
    def get_all_jobs(self, keyword: str = "", location: str = "") -> List[Dict]:
        """Retrieve jobs with optional filters"""
        query = {}
        if keyword:
            query["job_title"] = {"$regex": keyword, "$options": "i"}
        if location:
            query["location"] = {"$regex": location, "$options": "i"}
        
        return list(self.jobs_collection.find(query).limit(100))
    
    def get_job_by_id(self, job_id: str) -> Optional[Dict]:
        """Get a specific job by ID"""
        from bson import ObjectId
        return self.jobs_collection.find_one({"_id": ObjectId(job_id)})
    
    def close(self):
        """Close database connection"""
        self.client.close()
