import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from .base_scraper import BaseScraper
import requests
from bs4 import BeautifulSoup
from typing import List, Dict
from utils.logger import setup_logger

logger = setup_logger(__name__)

class RemoteOKScraper(BaseScraper):
    def __init__(self, delay: float = 2.0):
        super().__init__(delay)
        self.base_url = "https://remoteok.com"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
    
    def scrape(self) -> List[Dict]:
        """Scrape RemoteOK for job listings"""
        logger.info("Starting RemoteOK scraping...")
        jobs = []
        
        try:
            response = self._retry_wrapper(
                requests.get,
                self.base_url,
                headers=self.headers,
                timeout=self.timeout
            )
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, "html.parser")
            job_elements = soup.find_all("tr", class_="job")
            
            logger.info(f"Found {len(job_elements)} job listings")
            
            for element in job_elements[:50]:  # Limit to 50 jobs
                job_data = self._parse_job_element(element)
                if job_data:
                    jobs.append(job_data)
                self._rate_limit()
            
            logger.info(f"Successfully scraped {len(jobs)} jobs from RemoteOK")
            return jobs
        
        except Exception as e:
            logger.error(f"Error scraping RemoteOK: {str(e)}")
            return []
    
    def _parse_job_element(self, element) -> Dict:
        """Parse individual job element"""
        try:
            job_title = element.find("a", class_="job-title")
            company = element.find("a", class_="company")
            location = element.find("span", class_="location")
            job_url = job_title.get("href") if job_title else None
            
            if not all([job_title, company, location, job_url]):
                return None
            
            return {
                "job_title": job_title.text.strip(),
                "company": company.text.strip(),
                "location": location.text.strip(),
                "job_url": job_url if job_url.startswith("http") else self.base_url + job_url,
                "source": "RemoteOK",
                "salary": None,
                "job_description": None,
                "tags": []
            }
        except Exception as e:
            logger.debug(f"Error parsing job element: {str(e)}")
            return None
