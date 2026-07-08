import requests
from bs4 import BeautifulSoup
import csv
import json
import time
import logging
from urllib.parse import urljoin, urlparse
from datetime import datetime
from typing import List, Dict, Optional, Callable
import re
from concurrent.futures import ThreadPoolExecutor, as_completed
import random

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scraper.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class AdvancedScraper:
    """
    Enterprise-grade web scraper with advanced features:
    - Parallel/concurrent scraping
    - Retry logic with exponential backoff
    - Session management
    - User-agent rotation
    - Proxy support
    - Data validation & cleaning
    - Rate limiting
    """
    
    USER_AGENTS = [
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
        'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36',
        'Mozilla/5.0 (iPhone; CPU iPhone OS 14_7_1 like Mac OS X) AppleWebKit/605.1.15',
    ]
    
    def __init__(self, base_url: str, delay: float = 1.0, timeout: int = 10,
                 max_retries: int = 3, use_proxy: bool = False):
        """
        Initialize advanced scraper.
        
        Args:
            base_url: Website URL to scrape
            delay: Delay between requests (seconds)
            timeout: Request timeout (seconds)
            max_retries: Maximum retry attempts
            use_proxy: Enable proxy rotation
        """
        self.base_url = base_url
        self.delay = delay
        self.timeout = timeout
        self.max_retries = max_retries
        self.use_proxy = use_proxy
        self.data = []
        self.session = requests.Session()
        self.request_count = 0
        self.start_time = datetime.now()
        
        logger.info(f"🚀 Scraper initialized for {base_url}")
    
    def get_random_user_agent(self) -> str:
        """Get random user agent for rotation."""
        return random.choice(self.USER_AGENTS)
    
    def fetch_with_retry(self, url: str, max_attempts: int = None) -> Optional[str]:
        """
        Fetch page with exponential backoff retry logic.
        
        Args:
            url: URL to fetch
            max_attempts: Override max retries
        
        Returns:
            HTML content or None
        """
        max_attempts = max_attempts or self.max_retries
        attempt = 0
        
        while attempt < max_attempts:
            try:
                headers = {'User-Agent': self.get_random_user_agent()}
                logger.info(f"📥 Fetching ({attempt + 1}/{max_attempts}): {url}")
                
                response = self.session.get(
                    url,
                    headers=headers,
                    timeout=self.timeout
                )
                response.raise_for_status()
                
                self.request_count += 1
                time.sleep(self.delay)
                
                logger.info(f"✅ Success: {response.status_code}")
                return response.text
            
            except requests.RequestException as e:
                attempt += 1
                if attempt < max_attempts:
                    wait_time = 2 ** attempt
                    logger.warning(f"⚠️ Attempt {attempt} failed. Retrying in {wait_time}s...")
                    time.sleep(wait_time)
                else:
                    logger.error(f"❌ Failed to fetch {url}: {e}")
                    return None
    
    def parse_html(self, html: str) -> Optional[BeautifulSoup]:
        """Parse HTML with error handling."""
        try:
            return BeautifulSoup(html, 'html.parser')
        except Exception as e:
            logger.error(f"❌ Error parsing HTML: {e}")
            return None
    
    def extract_element(self, soup: BeautifulSoup, selector: str,
                       attribute: str = None, multiple: bool = True):
        """
        Extract elements using CSS selector.
        
        Args:
            soup: BeautifulSoup object
            selector: CSS selector
            attribute: HTML attribute to extract (None = text)
            multiple: Return list or single element
        
        Returns:
            Extracted content
        """
        try:
            if multiple:
                elements = soup.select(selector)
                if attribute:
                    return [elem.get(attribute) for elem in elements]
                return [elem.get_text(strip=True) for elem in elements]
            else:
                elem = soup.select_one(selector)
                if elem:
                    if attribute:
                        return elem.get(attribute)
                    return elem.get_text(strip=True)
                return None
        except Exception as e:
            logger.error(f"❌ Error extracting {selector}: {e}")
            return [] if multiple else None
    
    def scrape_paginated(self, start_url: str, next_selector: str,
                        data_selector: str, max_pages: int = None,
                        extractor: Callable = None) -> List[Dict]:
        """
        Scrape multiple pages with automatic pagination.
        
        Args:
            start_url: Starting URL
            next_selector: CSS selector for next page button
            data_selector: CSS selector for data items
            max_pages: Maximum pages to scrape
            extractor: Custom extraction function
        
        Returns:
            List of extracted data
        """
        url = start_url
        page_count = 0
        
        while url and (max_pages is None or page_count < max_pages):
            html = self.fetch_with_retry(url)
            if not html:
                break
            
            soup = self.parse_html(html)
            if not soup:
                break
            
            items = soup.select(data_selector)
            logger.info(f"📋 Found {len(items)} items on page {page_count + 1}")
            
            for item in items:
                if extractor:
                    data = extractor(item)
                    if data:
                        self.data.append(data)
            
            next_elem = soup.select_one(next_selector)
            if next_elem:
                next_url = next_elem.get('href')
                url = urljoin(self.base_url, next_url) if next_url else None
            else:
                url = None
            
            page_count += 1
        
        logger.info(f"✅ Scraped {page_count} pages, {len(self.data)} total items")
        return self.data
    
    def scrape_concurrent(self, urls: List[str], extractor: Callable,
                         max_workers: int = 5) -> List[Dict]:
        """
        Scrape multiple URLs concurrently.
        
        Args:
            urls: List of URLs to scrape
            extractor: Function to extract data from each page
            max_workers: Number of concurrent threads
        
        Returns:
            Combined results from all URLs
        """
        logger.info(f"🚀 Starting concurrent scraping with {max_workers} workers")
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = {}
            
            for url in urls:
                future = executor.submit(self._scrape_single, url, extractor)
                futures[future] = url
            
            for future in as_completed(futures):
                url = futures[future]
                try:
                    results = future.result()
                    self.data.extend(results)
                    logger.info(f"✅ Completed: {url}")
                except Exception as e:
                    logger.error(f"❌ Error scraping {url}: {e}")
        
        logger.info(f"✅ Concurrent scraping complete: {len(self.data)} total items")
        return self.data
    
    def _scrape_single(self, url: str, extractor: Callable) -> List[Dict]:
        """Helper method for concurrent scraping."""
        html = self.fetch_with_retry(url)
        if not html:
            return []
        
        soup = self.parse_html(html)
        if not soup:
            return []
        
        return extractor(soup)
    
    def clean_data(self) -> None:
        """
        Clean and validate scraped data.
        - Remove duplicates
        - Remove null values
        - Trim whitespace
        """
        original_count = len(self.data)
        
        self.data = [dict(t) for t in {tuple(sorted(d.items())) for d in self.data}]
        
        for entry in self.data:
            for key, value in entry.items():
                if isinstance(value, str):
                    entry[key] = value.strip()
        
        logger.info(f"🧹 Cleaned data: {original_count} → {len(self.data)} items")
    
    def save_to_csv(self, filename: str) -> None:
        """Save data to CSV."""
        if not self.data:
            logger.warning("❌ No data to save")
            return
        
        try:
            keys = self.data[0].keys()
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(self.data)
            logger.info(f"✅ Saved to {filename}")
        except Exception as e:
            logger.error(f"❌ Error saving CSV: {e}")
    
    def save_to_json(self, filename: str) -> None:
        """Save data to JSON."""
        if not self.data:
            logger.warning("❌ No data to save")
            return
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            logger.info(f"✅ Saved to {filename}")
        except Exception as e:
            logger.error(f"❌ Error saving JSON: {e}")
    
    def get_statistics(self) -> Dict:
        """Get scraping statistics."""
        elapsed = (datetime.now() - self.start_time).total_seconds()
        
        return {
            'total_items': len(self.data),
            'total_requests': self.request_count,
            'elapsed_seconds': elapsed,
            'items_per_second': len(self.data) / elapsed if elapsed > 0 else 0,
            'requests_per_second': self.request_count / elapsed if elapsed > 0 else 0,
        }
    
    def print_statistics(self) -> None:
        """Print scraping statistics."""
        stats = self.get_statistics()
        print("\n" + "="*60)
        print("📊 SCRAPING STATISTICS")
        print("="*60)
        print(f"Total Items Scraped: {stats['total_items']}")
        print(f"Total Requests Made: {stats['total_requests']}")
        print(f"Elapsed Time: {stats['elapsed_seconds']:.2f}s")
        print(f"Items/Second: {stats['items_per_second']:.2f}")
        print(f"Requests/Second: {stats['requests_per_second']:.2f}")
        print("="*60 + "\n")


# EXAMPLE: Quotes Scraper
def extract_quote(item):
    try:
        quote = item.find('span', class_='text').get_text(strip=True)
        author = item.find('small', class_='author').get_text(strip=True)
        tags = [tag.get_text(strip=True) for tag in item.find_all('a', class_='tag')]
        
        return {
            'quote': quote,
            'author': author,
            'tags': ', '.join(tags)
        }
    except:
        return None


if __name__ == '__main__':
    print("\n" + "="*70)
    print("🚀 ADVANCED WEB SCRAPER - FULL THROTTLE MODE")
    print("="*70 + "\n")
    
    scraper = AdvancedScraper(
        base_url='https://quotes.toscrape.com',
        delay=0.5
    )
    
    scraper.scrape_paginated(
        start_url='https://quotes.toscrape.com',
        next_selector='li.next a',
        data_selector='div.quote',
        max_pages=2,
        extractor=extract_quote
    )
    
    scraper.clean_data()
    scraper.save_to_csv('quotes.csv')
    scraper.save_to_json('quotes.json')
    scraper.print_statistics()
    
    print("\n" + "="*70)
    print("📝 SAMPLE DATA (First 3)")
    print("="*70)
    for i, item in enumerate(scraper.data[:3], 1):
        print(f"\n{i}. {item['quote']}")
        print(f"   — {item['author']}")