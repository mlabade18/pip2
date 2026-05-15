import os
import sys
import time
from pathlib import Path

# Add scraper directory to path
sys.path.insert(0, str(Path(__file__).parent))

from scrapers.remoteok_scraper import RemoteOKScraper
from scrapers.indeed_scraper import IndeedScraper
from utils.db import Database
from utils.logger import setup_logger

logger = setup_logger(__name__)

class ScraperService:
    def __init__(self):
        self.db = Database()
        self.remoteok_scraper = RemoteOKScraper(delay=2.0)
        self.indeed_scraper = IndeedScraper(delay=3.0)
    
    def run_all_scrapers(self):
        """Run all scrapers and save to database"""
        logger.info("=" * 50)
        logger.info("Starting scraping cycle")
        logger.info("=" * 50)
        
        try:
            # Scrape RemoteOK
            logger.info("Phase 1: Scraping RemoteOK (static)")
            remoteok_jobs = self.remoteok_scraper.scrape()
            logger.info(f"Phase 1 complete: {len(remoteok_jobs)} jobs found")
            
            # Scrape Indeed
            logger.info("Phase 2: Scraping Indeed (dynamic)")
            indeed_jobs = self.indeed_scraper.scrape(keyword="Python")
            logger.info(f"Phase 2 complete: {len(indeed_jobs)} jobs found")
            
            # Save to database
            total_saved = 0
            for job in remoteok_jobs + indeed_jobs:
                if self.db.insert_job(job):
                    total_saved += 1
            
            logger.info(f"Scraping cycle complete. Saved {total_saved} new jobs")
            logger.info("=" * 50)
            return total_saved
        
        except Exception as e:
            logger.error(f"Error in scraping cycle: {str(e)}", exc_info=True)
            return 0
    
    def run_continuous(self, interval: int = 3600):
        """Run scraper continuously at specified interval"""
        logger.info(f"Starting continuous scraping (interval: {interval}s)")
        cycle_count = 0
        try:
            while True:
                cycle_count += 1
                logger.info(f"\n--- Scraping Cycle #{cycle_count} ---")
                self.run_all_scrapers()
                logger.info(f"Waiting {interval}s until next scrape...")
                time.sleep(interval)
        except KeyboardInterrupt:
            logger.info("Scraper stopped by user")
        except Exception as e:
            logger.error(f"Critical error in continuous mode: {str(e)}", exc_info=True)

if __name__ == "__main__":
    service = ScraperService()
    
    # Run once or continuously
    run_mode = os.getenv("RUN_MODE", "continuous")
    
    if run_mode == "once":
        logger.info("Running in ONE-TIME mode")
        service.run_all_scrapers()
    else:
        interval = int(os.getenv("SCRAPE_INTERVAL", "3600"))
        logger.info(f"Running in CONTINUOUS mode (interval: {interval}s)")
        service.run_continuous(interval)
