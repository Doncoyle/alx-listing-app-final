# 🚀 Advanced Web Scraping Guide - Full Throttle Edition

## Table of Contents
1. [Installation](#installation)
2. [Quick Start](#quick-start)
3. [Advanced Features](#advanced-features)
4. [Examples](#examples)
5. [Best Practices](#best-practices)
6. [Troubleshooting](#troubleshooting)

## Installation

### Prerequisites
- Python 3.7+
- pip (Python package manager)

### Setup

```bash
# Install dependencies
pip install requests beautifulsoup4 lxml

# Optional: For advanced features
pip install selenium pandas
```

## Quick Start

### Basic Example: Scrape Quotes

```python
from scraper_basic import WebScraper

# Initialize scraper
scraper = WebScraper(
    base_url='https://quotes.toscrape.com',
    delay=1  # 1 second between requests
)

# Scrape quotes
scraper.extract_quotes_with_authors(
    url='https://quotes.toscrape.com',
    max_pages=3
)

# Save results
scraper.save_to_csv('quotes.csv')
scraper.save_to_json('quotes.json')
```

## Advanced Features

### 1. **Retry Logic with Exponential Backoff**

Automatically retries failed requests with increasing wait times:

```python
from scraper_advanced import AdvancedScraper

scraper = AdvancedScraper(
    base_url='https://example.com',
    max_retries=3  # Retry up to 3 times
)

html = scraper.fetch_with_retry(url)
```

### 2. **User-Agent Rotation**

Prevents detection by rotating user agents:

```python
# Automatically rotates through multiple user agents
scraper.fetch_with_retry(url)  # Uses random user agent
```

### 3. **Concurrent Scraping**

Scrape multiple URLs in parallel:

```python
urls = [
    'https://example.com/page1',
    'https://example.com/page2',
    'https://example.com/page3',
]

def extract_data(soup):
    items = []
    for item in soup.find_all('div', class_='item'):
        items.append({'title': item.find('h2').text})
    return items

scraper.scrape_concurrent(
    urls=urls,
    extractor=extract_data,
    max_workers=5  # 5 parallel threads
)
```

### 4. **Automatic Pagination**

Handle multiple pages automatically:

```python
def extract_quote(item):
    return {
        'quote': item.find('span', class_='text').text,
        'author': item.find('small', class_='author').text
    }

scraper.scrape_paginated(
    start_url='https://quotes.toscrape.com',
    next_selector='li.next a',        # Selector for next button
    data_selector='div.quote',         # Selector for data items
    max_pages=10,
    extractor=extract_quote
)
```

### 5. **Data Cleaning**

Automatically clean and deduplicate data:

```python
scraper.clean_data()  # Removes duplicates, trims whitespace
```

### 6. **Export Formats**

```python
# CSV
scraper.save_to_csv('output.csv')

# JSON
scraper.save_to_json('output.json')
```

### 7. **Performance Statistics**

```python
scraper.print_statistics()
# Output:
# Total Items Scraped: 100
# Total Requests Made: 10
# Elapsed Time: 12.34s
# Items/Second: 8.1
# Requests/Second: 0.81
```

## Examples

### Example 1: Basic Quote Scraping

```python
from scraper_basic import WebScraper

scraper = WebScraper('https://quotes.toscrape.com')
scraper.extract_quotes_with_authors('https://quotes.toscrape.com', max_pages=2)
scraper.save_to_csv('quotes.csv')
scraper.display_data(limit=5)
```

### Example 2: Advanced Multi-Page Scraping with Concurrency

```python
from scraper_advanced import AdvancedScraper

def extract_quote(item):
    try:
        return {
            'quote': item.find('span', class_='text').text,
            'author': item.find('small', class_='author').text,
            'tags': ', '.join([tag.text for tag in item.find_all('a', class_='tag')])
        }
    except:
        return None

scraper = AdvancedScraper(
    base_url='https://quotes.toscrape.com',
    delay=0.5,
    max_retries=3
)

scraper.scrape_paginated(
    start_url='https://quotes.toscrape.com',
    next_selector='li.next a',
    data_selector='div.quote',
    max_pages=5,
    extractor=extract_quote
)

scraper.clean_data()
scraper.save_to_csv('quotes.csv')
scraper.save_to_json('quotes.json')
scraper.print_statistics()
```

### Example 3: Extract Data with Custom Selectors

```python
from scraper_advanced import AdvancedScraper

scraper = AdvancedScraper('https://example.com')

html = scraper.fetch_with_retry('https://example.com')
soup = scraper.parse_html(html)

# Extract single element
title = scraper.extract_element(soup, 'h1.title', multiple=False)

# Extract multiple elements
links = scraper.extract_element(soup, 'a', attribute='href')

# Extract attribute values
images = scraper.extract_element(soup, 'img', attribute='src')
```

## Best Practices

### 1. **Respect robots.txt**

```python
# Check robots.txt before scraping
# Example: https://example.com/robots.txt

# Always check if scraping is allowed
```

### 2. **Rate Limiting**

```python
# Use appropriate delays to avoid overloading servers
scraper = AdvancedScraper(
    base_url='https://example.com',
    delay=2.0  # 2 seconds between requests
)
```

### 3. **Error Handling**

```python
try:
    html = scraper.fetch_with_retry(url)
    if html:
        soup = scraper.parse_html(html)
        # Process data
except Exception as e:
    print(f"Error: {e}")
```

### 4. **User-Agent Spoofing**

```python
# Automatically handled by scrapers
# Rotates through multiple user agents to appear legitimate
```

### 5. **Session Management**

```python
# The scraper maintains a session for cookie handling
# Useful for websites that require authentication
```

### 6. **Data Validation**

```python
# Validate scraped data before saving
if 'title' in entry and 'price' in entry:
    if entry['price'] and entry['price'] != 'N/A':
        valid_data.append(entry)
```

## Troubleshooting

### Issue: Connection Timeout

```python
# Increase timeout
scraper = AdvancedScraper(
    base_url='https://example.com',
    timeout=20  # 20 seconds
)
```

### Issue: 403 Forbidden / Blocked by Website

```python
# Increase delays and add user-agent rotation
scraper = AdvancedScraper(
    base_url='https://example.com',
    delay=2.0,  # 2 second delay
    max_retries=5
)
```

### Issue: JavaScript-Rendered Content Not Loading

```python
# Use Selenium for JavaScript rendering
# (Install: pip install selenium)
# See advanced setup for Selenium implementation
```

### Issue: Rate Limited (HTTP 429)

```python
# Increase delay and reduce max_workers
scraper = AdvancedScraper(
    base_url='https://example.com',
    delay=3.0,  # Longer delay
    max_retries=5
)

# For concurrent scraping
scraper.scrape_concurrent(
    urls=urls,
    extractor=extract_data,
    max_workers=2  # Fewer workers
)
```

## Legal & Ethical Considerations

⚠️ **Always check the website's Terms of Service and robots.txt before scraping.**

- ✅ Respect rate limits
- ✅ Honor robots.txt directives
- ✅ Use appropriate delays
- ✅ Identify yourself with a User-Agent
- ✅ Don't overload servers
- ✅ Use scraped data responsibly

---

## Resources

- [BeautifulSoup Documentation](https://www.crummy.com/software/BeautifulSoup/bs4/doc/)
- [Requests Documentation](https://docs.python-requests.org/)
- [Web Scraping Ethics](https://www.scrapehero.com/web-scraping-best-practices/)
