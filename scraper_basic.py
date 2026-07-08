import requests
from bs4 import BeautifulSoup
import csv
import json
import time
from urllib.parse import urljoin


class WebScraper:
    """
    A comprehensive web scraper for extracting data from websites.
    Includes error handling, rate limiting, and data export options.
    """
    
    def __init__(self, base_url, headers=None, delay=1):
        """
        Initialize the scraper.
        
        Args:
            base_url: The website URL to scrape
            headers: Optional custom headers (default: mimics a browser)
            delay: Delay between requests in seconds (default: 1)
        """
        self.base_url = base_url
        self.delay = delay
        self.headers = headers or {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        self.data = []
    
    def fetch_page(self, url):
        """Fetch a webpage with error handling."""
        try:
            print(f"📥 Fetching: {url}")
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            time.sleep(self.delay)
            return response.text
        except requests.RequestException as e:
            print(f"❌ Error fetching {url}: {e}")
            return None
    
    def parse_html(self, html):
        """Parse HTML content."""
        if html:
            return BeautifulSoup(html, 'html.parser')
        return None
    
    def extract_quotes_with_authors(self, url, max_pages=None):
        """
        Extract quotes and authors from quotes.toscrape.com
        
        Args:
            url: Starting URL
            max_pages: Maximum number of pages to scrape (None = all)
        """
        print("\n🚀 Starting quote scraper...\n")
        page_count = 0
        
        while url and (max_pages is None or page_count < max_pages):
            html = self.fetch_page(url)
            soup = self.parse_html(html)
            
            if not soup:
                break
            
            quotes = soup.find_all('span', class_='text')
            authors = soup.find_all('small', class_='author')
            tags = soup.find_all('div', class_='tags-box')
            
            for quote, author, tag_box in zip(quotes, authors, tags):
                tag_list = [tag.text.strip() for tag in tag_box.find_all('a', class_='tag')]
                
                entry = {
                    'quote': quote.text,
                    'author': author.text,
                    'tags': ', '.join(tag_list)
                }
                self.data.append(entry)
                print(f"✅ {entry['author']}")
            
            next_btn = soup.find('li', class_='next')
            if next_btn and next_btn.a:
                url = urljoin(self.base_url, next_btn.a['href'])
                page_count += 1
            else:
                url = None
        
        print(f"\n📊 Total quotes scraped: {len(self.data)}\n")
    
    def save_to_csv(self, filename='scraped_data.csv'):
        """Save scraped data to CSV file."""
        if not self.data:
            print("❌ No data to save")
            return
        
        try:
            keys = self.data[0].keys()
            with open(filename, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(self.data)
            print(f"✅ Data saved to {filename}")
        except Exception as e:
            print(f"❌ Error saving to CSV: {e}")
    
    def save_to_json(self, filename='scraped_data.json'):
        """Save scraped data to JSON file."""
        if not self.data:
            print("❌ No data to save")
            return
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=2, ensure_ascii=False)
            print(f"✅ Data saved to {filename}")
        except Exception as e:
            print(f"❌ Error saving to JSON: {e}")
    
    def display_data(self, limit=None):
        """Display scraped data in terminal."""
        display_data = self.data[:limit] if limit else self.data
        
        for i, entry in enumerate(display_data, 1):
            print(f"\n{'='*60}")
            print(f"📌 Entry #{i}")
            print(f"{'='*60}")
            for key, value in entry.items():
                print(f"{key.upper()}: {value}")
    
    def search_data(self, keyword):
        """Search data for a keyword across all fields."""
        results = []
        for entry in self.data:
            for value in entry.values():
                if keyword.lower() in str(value).lower():
                    results.append(entry)
                    break
        return results


if __name__ == "__main__":
    print("="*60)
    print("WEB SCRAPING - FULL THROTTLE MODE 🚀")
    print("="*60)
    
    scraper = WebScraper(base_url='https://quotes.toscrape.com', delay=1)
    scraper.extract_quotes_with_authors('https://quotes.toscrape.com', max_pages=2)
    
    scraper.save_to_csv('quotes.csv')
    scraper.save_to_json('quotes.json')
    
    scraper.display_data(limit=3)
    
    print("\n" + "="*60)
    print("SEARCH DEMO")
    print("="*60)
    results = scraper.search_data('life')
    print(f"\n🔍 Found {len(results)} quotes containing 'life':")
    for i, result in enumerate(results[:3], 1):
        print(f"\n{i}. {result['quote']}")
        print(f"   — {result['author']}")