from pymongo import MongoClient
from pymongo.errors import ServerSelectionTimeoutError
import os
import logging
import time

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Singleton database manager"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseManager, cls).__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        
        self.client = None
        self.db = None
        self.jobs_collection = None
        self._initialized = True
    
    def connect(self, mongo_url: str, retries: int = 5) -> bool:
        """Connect to MongoDB with retry logic"""
        for attempt in range(retries):
            try:
                logger.info(f"Connecting to MongoDB (attempt {attempt + 1}/{retries})...")
                self.client = MongoClient(mongo_url, serverSelectionTimeoutMS=5000)
                self.client.admin.command("ping")
                self.db = self.client["job_scraper"]
                self.jobs_collection = self.db["jobs"]
                logger.info(f"✅ Successfully connected to MongoDB at {mongo_url}")
                return True
            except ServerSelectionTimeoutError:
                logger.warning(f"MongoDB connection attempt {attempt + 1} failed")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    logger.error("Failed to connect to MongoDB after all retries")
                    return False
            except Exception as e:
                logger.error(f"Connection error: {str(e)}")
                if attempt < retries - 1:
                    time.sleep(2 ** attempt)
                else:
                    return False
    
    def create_indexes(self):
        """Create database indexes"""
        if self.jobs_collection is None:
            logger.error("Cannot create indexes - collection not initialized")
            return False
        
        try:
            self.jobs_collection.create_index([("job_title", 1), ("location", 1)])
            self.jobs_collection.create_index([("job_url", 1)], unique=True)
            self.jobs_collection.create_index([("created_at", -1)])
            logger.info("✅ Database indexes created successfully")
            return True
        except Exception as e:
            logger.error(f"Error creating indexes: {str(e)}")
            return False
    
    def is_connected(self) -> bool:
        """Check if connected to database"""
        try:
            if self.client is not None and self.jobs_collection is not None:
                self.client.admin.command("ping")
                return True
        except Exception as e:
            logger.error(f"Database health check failed: {str(e)}")
        return False
    
    def close(self):
        """Close database connection"""
        try:
            if self.client is not None:
                self.client.close()
                logger.info("✅ Database connection closed")
        except Exception as e:
            logger.error(f"Error closing database: {str(e)}")

# Global instance
db_manager = DatabaseManager()
