import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from .base_scraper import BaseScraper
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from typing import List, Dict
import os
from utils.logger import setup_logger

logger = setup_logger(__name__)

class IndeedScraper(BaseScraper):
    def __init__(self, delay: float = 3.0):
        super().__init__(delay)
        self.base_url = "https://www.indeed.com"
        self.selenium_url = os.getenv("SELENIUM_URL", "http://localhost:4444")
        self.driver = None
    
    def _init_driver(self):
        """Initialize Selenium WebDriver"""
        try:
            options = webdriver.ChromeOptions()
            options.add_argument("--headless")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64)")
            
            # Connect to remote Selenium service
            self.driver = webdriver.Remote(
                command_executor=f"{self.selenium_url}/wd/hub",
                options=options
            )
            self.driver.set_page_load_timeout(self.timeout)
            logger.info("Selenium driver initialized")
        except Exception as e:
            logger.error(f"Failed to initialize Selenium driver: {str(e)}")
            raise
    
    def scrape(self, keyword: str = "Python") -> List[Dict]:
        """Scrape Indeed for job listings"""
        logger.info(f"Starting Indeed scraping for keyword: {keyword}...")
        jobs = []
        
        try:
            self._init_driver()
            search_url = f"{self.base_url}/jobs?q={keyword}&sort=date"
            
            self.driver.get(search_url)
            WebDriverWait(self.driver, self.timeout).until(
                EC.presence_of_all_elements_located((By.CLASS_NAME, "job-search-result"))
            )
            
            # Scrape only first 2 pages
            for page in range(2):
                job_elements = self.driver.find_elements(
                    By.CLASS_NAME, "job-search-result"
                )
                
                logger.info(f"Page {page + 1}: Found {len(job_elements)} jobs")
                
                for element in job_elements[:25]:
                    try:
                        job_data = self._parse_job_element(element)
                        if job_data:
                            jobs.append(job_data)
                    except Exception as e:
                        logger.debug(f"Error parsing job: {str(e)}")
                    
                    self._rate_limit()
                
                # Navigate to next page
                if page < 1:
                    try:
                        next_btn = self.driver.find_element(By.XPATH, "//a[@aria-label='Next']")
                        next_btn.click()
                        WebDriverWait(self.driver, self.timeout).until(
                            EC.staleness_of(job_elements[0])
                        )
                    except:
                        logger.info("No next page available")
                        break
            
            logger.info(f"Successfully scraped {len(jobs)} jobs from Indeed")
            return jobs
        
        except Exception as e:
            logger.error(f"Error scraping Indeed: {str(e)}")
            return []
        
        finally:
            if self.driver:
                self.driver.quit()
    
    def _parse_job_element(self, element) -> Dict:
        """Parse individual job element"""
        try:
            title = element.find_element(By.CSS_SELECTOR, "h2 a").text
            company = element.find_element(By.CSS_SELECTOR, "[data-company-name]").text
            location = element.find_element(By.CSS_SELECTOR, "[data-job-location]").text
            job_url = element.find_element(By.CSS_SELECTOR, "h2 a").get_attribute("href")
            
            salary = None
            try:
                salary = element.find_element(By.CSS_SELECTOR, ".salary-snippet").text
            except:
                pass
            
            return {
                "job_title": title,
                "company": company,
                "location": location,
                "job_url": job_url,
                "source": "Indeed",
                "salary": salary,
                "job_description": None,
                "tags": []
            }
        except Exception as e:
            logger.debug(f"Error parsing Indeed job: {str(e)}")
            return None
