# Browser Automation Patterns

## Playwright and Chrome MCP for InsightCR

### Installation

```bash
pip install playwright
playwright install chromium
```

### Basic Browser Setup

```python
from playwright.sync_api import sync_playwright
import os

class INECBrowser:
    """Browser automation for INEC data portal."""
    
    def __init__(self, headless: bool = True):
        """Initialize browser.
        
        Args:
            headless: Run browser in headless mode.
        """
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None
        self.headless = headless
    
    def __enter__(self):
        """Context manager entry."""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.context = self.browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        )
        self.page = self.context.new_page()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()
    
    def navigate(self, url: str, wait_for: str = "networkidle") -> None:
        """Navigate to URL.
        
        Args:
            url: Target URL.
            wait_for: Load state to wait for.
        """
        self.page.goto(url)
        self.page.wait_for_load_state(wait_for)
```

### Search and Discovery Patterns

```python
def search_datasets(page, query: str) -> list:
    """Search for datasets on INEC portal.
    
    Args:
        page: Playwright page object.
        query: Search query string.
    
    Returns:
        List of dataset dictionaries.
    """
    url = f"https://datosabiertos.inec.cr/es/search?s={query}"
    page.goto(url)
    page.wait_for_load_state("networkidle")
    
    datasets = []
    
    # Wait for results to load
    page.wait_for_selector("a[href*='/dataset/']", timeout=10000)
    
    # Extract dataset links
    links = page.query_selector_all("a[href*='/dataset/']")
    
    for link in links:
        datasets.append({
            'title': link.inner_text().strip(),
            'url': link.get_attribute('href')
        })
    
    return datasets
```

### Pagination Handling

```python
def handle_pagination(page, max_pages: int = 10) -> list:
    """Handle paginated search results.
    
    Args:
        page: Playwright page object.
        max_pages: Maximum pages to scrape.
    
    Returns:
        List of all dataset URLs.
    """
    all_datasets = []
    current_page = 1
    
    while current_page <= max_pages:
        # Extract datasets from current page
        datasets = search_datasets(page, "")
        all_datasets.extend(datasets)
        
        # Try to click next page
        next_button = page.query_selector("a[rel='next'], button:has-text('Siguiente')")
        
        if not next_button:
            break
        
        next_button.click()
        page.wait_for_load_state("networkidle")
        current_page += 1
    
    return all_datasets
```

### Infinite Scroll Handling

```python
def handle_infinite_scroll(page, max_scrolls: int = 20) -> list:
    """Handle infinite scroll for loading more results.
    
    Args:
        page: Playwright page object.
        max_scrolls: Maximum scroll iterations.
    
    Returns:
        List of dataset URLs.
    """
    datasets = []
    last_height = page.evaluate("document.body.scrollHeight")
    
    for _ in range(max_scrolls):
        # Scroll to bottom
        page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
        
        # Wait for new content
        page.wait_for_timeout(2000)
        
        # Check if new content loaded
        new_height = page.evaluate("document.body.scrollHeight")
        if new_height == last_height:
            break
        
        last_height = new_height
    
    # Extract all visible datasets
    links = page.query_selector_all("a[href*='/dataset/']")
    for link in links:
        datasets.append(link.get_attribute('href'))
    
    return list(set(datasets))  # Remove duplicates
```

### CSV Download Handling

```python
import requests
from pathlib import Path

def download_csv(page, dataset_url: str, output_dir: str) -> str:
    """Navigate to dataset and download CSV.
    
    Args:
        page: Playwright page object.
        dataset_url: URL of the dataset page.
        output_dir: Directory to save downloaded files.
    
    Returns:
        Path to downloaded file or None.
    """
    page.goto(dataset_url)
    page.wait_for_load_state("networkidle")
    
    # Look for CSV download link
    # Try multiple selectors for different page layouts
    csv_selectors = [
        "a[href$='.csv']",
        "a:has-text('CSV')",
        "a:has-text('csv')",
        "button:has-text('Descargar')",
        "a[download$='.csv']"
    ]
    
    csv_url = None
    for selector in csv_selectors:
        element = page.query_selector(selector)
        if element:
            csv_url = element.get_attribute('href')
            if csv_url:
                break
    
    if not csv_url:
        return None
    
    # Download file
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    filename = dataset_url.split('/')[-1] + ".csv"
    output_path = output_dir / filename
    
    # Use requests for download (more reliable for large files)
    response = requests.get(csv_url, timeout=300)
    response.raise_for_status()
    
    output_path.write_bytes(response.content)
    
    return str(output_path)
```

### Dataset Metadata Extraction

```python
def extract_dataset_metadata(page, url: str) -> dict:
    """Extract metadata from dataset page.
    
    Args:
        page: Playwright page object.
        url: Dataset URL.
    
    Returns:
        Dictionary with metadata.
    """
    page.goto(url)
    page.wait_for_load_state("networkidle")
    
    metadata = {
        'url': url,
        'title': None,
        'description': None,
        'format': None,
        'updated_date': None,
        'download_url': None
    }
    
    # Extract title
    title_elem = page.query_selector("h1, h2[class*='title']")
    if title_elem:
        metadata['title'] = title_elem.inner_text().strip()
    
    # Extract description
    desc_elem = page.query_selector("div[class*='description'], .notes")
    if desc_elem:
        metadata['description'] = desc_elem.inner_text().strip()
    
    # Extract format
    format_elem = page.query_selector("span[class*='format'], a[href$='.csv']")
    if format_elem:
        metadata['format'] = format_elem.inner_text().strip()
    
    # Extract updated date
    date_elem = page.query_selector("date, time, span[class*='date']")
    if date_elem:
        metadata['updated_date'] = date_elem.inner_text().strip()
    
    # Extract download URL
    download_elem = page.query_selector("a[href$='.csv'], a[download*='csv']")
    if download_elem:
        metadata['download_url'] = download_elem.get_attribute('href')
    
    return metadata
```

### Complete Scraper Implementation

```python
import json
from datetime import datetime
from pathlib import Path

def scrape_inec_datasets(search_query: str = "", output_dir: str = "data/raw") -> list:
    """Complete INEC dataset scraping workflow.
    
    Args:
        search_query: Search query for filtering datasets.
        output_dir: Directory to save downloaded files.
    
    Returns:
        List of downloaded dataset metadata.
    """
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    downloaded = []
    
    with INECBrowser(headless=True) as browser:
        # Navigate to search
        url = f"https://datosabiertos.inec.cr/es/search?s={search_query}"
        browser.page.goto(url)
        browser.page.wait_for_load_state("networkidle")
        
        # Get all dataset URLs
        dataset_urls = handle_infinite_scroll(browser.page, max_scrolls=10)
        
        print(f"Found {len(dataset_urls)} datasets")
        
        # Download each dataset
        for i, dataset_url in enumerate(dataset_urls):
            try:
                print(f"Downloading {i+1}/{len(dataset_urls)}: {dataset_url}")
                
                file_path = download_csv(browser.page, dataset_url, output_dir)
                
                if file_path:
                    metadata = extract_dataset_metadata(browser.page, dataset_url)
                    metadata['file_path'] = file_path
                    metadata['downloaded_at'] = datetime.now().isoformat()
                    downloaded.append(metadata)
                    
            except Exception as e:
                print(f"Error downloading {dataset_url}: {e}")
                continue
    
    # Save inventory
    inventory_path = Path("dataset_inventory.json")
    with open(inventory_path, 'w', encoding='utf-8') as f:
        json.dump(downloaded, f, indent=2, ensure_ascii=False)
    
    print(f"Downloaded {len(downloaded)} datasets")
    return downloaded
```

### Error Handling

```python
from playwright.sync_api import TimeoutError as PlaywrightTimeout

def safe_navigate(page, url: str, retries: int = 3) -> bool:
    """Navigate with retry logic.
    
    Args:
        page: Playwright page object.
        url: Target URL.
        retries: Number of retry attempts.
    
    Returns:
        True if navigation successful.
    """
    for attempt in range(retries):
        try:
            page.goto(url, timeout=30000)
            page.wait_for_load_state("networkidle", timeout=30000)
            return True
        except PlaywrightTimeout:
            print(f"Timeout on attempt {attempt + 1}/{retries}")
            if attempt < retries - 1:
                page.wait_for_timeout(5000)  # Wait before retry
        except Exception as e:
            print(f"Navigation error: {e}")
            break
    
    return False
```

### Rate Limiting

```python
import time

class RateLimiter:
    """Rate limiter for API/scraping requests."""
    
    def __init__(self, min_interval: float = 2.0):
        """Initialize rate limiter.
        
        Args:
            min_interval: Minimum seconds between requests.
        """
        self.min_interval = min_interval
        self.last_request = 0
    
    def wait(self) -> None:
        """Wait if necessary to maintain rate limit."""
        elapsed = time.time() - self.last_request
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_request = time.time()
```
