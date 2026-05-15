import time
from abc import ABC, abstractmethod
from typing import List, Dict

# Import logger directly (no relative imports)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils.logger import setup_logger

logger = setup_logger(__name__)

class BaseScraper(ABC):
    def __init__(self, delay: float = 2.0):
        self.delay = delay
        self.retry_attempts = 3
        self.timeout = 10
    
    @abstractmethod
    def scrape(self) -> List[Dict]:
        """Scrape jobs from target website"""
        pass
    
    def _rate_limit(self):
        """Rate limiting - wait between requests"""
        time.sleep(self.delay)
    
    def _retry_wrapper(self, func, *args, **kwargs):
        """Retry mechanism for failed requests"""
        for attempt in range(self.retry_attempts):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                logger.warning(f"Attempt {attempt + 1} failed: {str(e)}")
                if attempt == self.retry_attempts - 1:
                    logger.error(f"All retry attempts failed for {func.__name__}")
                    raise
                time.sleep(2 ** attempt)  # Exponential backoff
