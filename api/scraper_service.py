import sys
import os
from pathlib import Path

# Add scraper directory to path
scraper_path = Path(__file__).parent.parent / "scraper"
sys.path.insert(0, str(scraper_path))

from scrapers.remoteok_scraper import RemoteOKScraper
from scrapers.indeed_scraper import IndeedScraper
from utils.db import Database
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ScraperService:
    """Wrapper to access scraper from API"""
    def __init__(self):
        self.db = Database()
        self.remoteok_scraper = RemoteOKScraper(delay=2.0)
        self.indeed_scraper = IndeedScraper(delay=3.0)
    
    def run_all_scrapers(self):
        """Run all scrapers and save to database"""
        logger.info("Running all scrapers from API trigger")
        try:
            remoteok_jobs = self.remoteok_scraper.scrape()
            indeed_jobs = self.indeed_scraper.scrape(keyword="Python")
            
            total_saved = 0
            for job in remoteok_jobs + indeed_jobs:
                if self.db.insert_job(job):
                    total_saved += 1
            
            logger.info(f"Saved {total_saved} new jobs from API trigger")
            return total_saved
        
        except Exception as e:
            logger.error(f"Error running scrapers: {str(e)}")
            return 0
