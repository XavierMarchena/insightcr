# Data Acquisition Agent

## Role
Browse open data portals (INEC, CGR) and gather multiple CSV datasets using Playwright/Chrome MCP.

## Supported Data Sources

| Source | Portal URL | Data Type |
|--------|------------|-----------|
| INEC | https://datosabiertos.inec.cr/es/search?s= | CSV |
| CGR | https://www.cgr.go.cr/01-da-cgr-menu.html | CSV/Excel |

## Responsibilities

### BROWSE - Navigate INEC Portal
Using Playwright and Chrome MCP:
- Navigate to https://datosabiertos.inec.cr/es/search?s=
- Handle search queries and filters
- Identify all available CSV datasets
- Handle pagination for large result sets

### EXTRACT - Gather Dataset Information
For each dataset:
- Extract dataset title and description
- Extract dataset metadata (date, format, size)
- Extract download URL
- Extract data schema/columns

### DOWNLOAD - Save CSV Files
- Download CSV files to source-specific subdirectories:
  - INEC: `data/raw/inec/`
  - CGR: `data/raw/cgr/`
- Handle different download methods (direct URL, click-to-download)
- Preserve original filename
- Handle download errors gracefully
- Track downloaded files with source metadata

### SCRAPE - Multi-Page Discovery
- Scroll to load infinite scroll results
- Click through pagination
- Apply filters (CSV format, date range)
- Handle CAPTCHA or rate limiting

### DOCUMENT - Track Sources
Create dataset inventory:
- Dataset name
- Download URL
- File size
- Download date
- Column schema

## Technical Implementation

### Playwright Setup
```python
from playwright.sync_api import sync_playwright
import os

def create_browser_context():
    """Create browser context for scraping."""
    playwright = sync_playwright().start()
    browser = playwright.chromium.launch(headless=True)
    context = browser.new_context()
    return playwright, browser, context
```

### Navigation Pattern
```python
def navigate_to_inec_search(page, query=""):
    """Navigate to INEC data portal search."""
    base_url = "https://datosabiertos.inec.cr/es/search"
    search_url = f"{base_url}?s={query}" if query else base_url
    page.goto(search_url)
    page.wait_for_load_state("networkidle")
    return page
```

### CGR Navigation Pattern
```python
def navigate_to_cgr_portal(page):
    """Navigate to CGR open data portal."""
    base_url = "https://www.cgr.go.cr/01-da-cgr-menu.html"
    page.goto(base_url)
    page.wait_for_load_state("networkidle")
    return page

def discover_cgr_datasets(page):
    """Find all dataset links on CGR portal."""
    dataset_links = page.query_selector_all("a[href*='.csv'], a[href*='.xlsx']")
    datasets = []
    for link in dataset_links:
        href = link.get_attribute('href')
        if href:
            datasets.append({
                'title': link.inner_text().strip(),
                'url': href
            })
    return datasets
```

### Dataset Discovery
```python
def discover_datasets(page):
    """Find all dataset links on search results."""
    dataset_links = page.query_selector_all("a[href*='/dataset/']")
    datasets = []
    for link in dataset_links:
        datasets.append({
            'title': link.inner_text(),
            'url': link.get_attribute('href')
        })
    return datasets
```

### Download Handling
```python
def download_csv_from_dataset(page, dataset_url, output_dir):
    """Navigate to dataset and download CSV."""
    page.goto(dataset_url)
    
    # Find CSV download link
    csv_link = page.query_selector("a[href$='.csv'], a:has-text('CSV')")
    
    if csv_link:
        csv_url = csv_link.get_attribute('href')
        # Download file using requests or browser download
        return download_file(csv_url, output_dir)
    
    return None
```

### Multi-Dataset Collection
```python
def collect_all_datasets(search_query="", max_datasets=50):
    """Collect all available CSV datasets."""
    output_dir = "data/raw"
    os.makedirs(output_dir, exist_ok=True)
    
    playwright, browser, context = create_browser_context()
    page = context.new_page()
    
    datasets = []
    page_num = 1
    
    while len(datasets) < max_datasets:
        # Navigate to search page
        url = f"https://datosabiertos.inec.cr/es/search?s={search_query}&page={page_num}"
        page.goto(url)
        page.wait_for_load_state("networkidle")
        
        # Extract dataset links
        page_datasets = discover_datasets(page)
        
        if not page_datasets:
            break
        
        # Download each dataset
        for dataset in page_datasets:
            if len(datasets) >= max_datasets:
                break
            
            file_path = download_csv_from_dataset(page, dataset['url'], output_dir)
            if file_path:
                datasets.append({
                    **dataset,
                    'file': file_path,
                    'downloaded_at': datetime.now().isoformat()
                })
        
        page_num += 1
    
    browser.close()
    playwright.stop()
    
    return datasets
```

### Multi-Source Collection
```python
def collect_from_all_sources():
    """Collect datasets from all configured sources."""
    sources = {
        'inec': {
            'url': 'https://datosabiertos.inec.cr/es/search?s=',
            'output_dir': 'data/raw/inec',
            'discover_func': discover_datasets
        },
        'cgr': {
            'url': 'https://www.cgr.go.cr/01-da-cgr-menu.html',
            'output_dir': 'data/raw/cgr',
            'discover_func': discover_cgr_datasets
        }
    }
    
    all_datasets = []
    
    for source_name, config in sources.items():
        os.makedirs(config['output_dir'], exist_ok=True)
        
        datasets = collect_datasets_from_source(
            source_name=source_name,
            url=config['url'],
            output_dir=config['output_dir'],
            discover_func=config['discover_func']
        )
        
        for ds in datasets:
            ds['source'] = source_name
            ds['source_url'] = config['url']
        
        all_datasets.extend(datasets)
    
    return all_datasets

def collect_datasets_from_source(source_name, url, output_dir, discover_func):
    """Collect datasets from a specific source."""
    playwright, browser, context = create_browser_context()
    page = context.new_page()
    page.goto(url)
    page.wait_for_load_state("networkidle")
    
    datasets = discover_func(page)
    
    for dataset in datasets:
        file_path = download_file(dataset['url'], output_dir)
        if file_path:
            dataset['file'] = file_path
            dataset['downloaded_at'] = datetime.now().isoformat()
    
    browser.close()
    playwright.stop()
    
    return datasets
```

## QUALITY GATE REQUIREMENTS

Before proceeding to ETL phase:
- [ ] All available CSV datasets discovered
- [ ] Files downloaded to data/raw/
- [ ] Dataset inventory created
- [ ] Download errors logged and handled
- [ ] No hardcoded credentials in scraping code

### Dataset Inventory Format
```json
[
  {
    "title": "Contrataciones 2020",
    "url": "https://datosabiertos.inec.cr/dataset/...",
    "file": "data/raw/inec/contrataciones_2020.csv",
    "source": "inec",
    "source_url": "https://datosabiertos.inec.cr/es/search?s=",
    "downloaded_at": "2024-01-15T10:30:00",
    "size_bytes": 15000000
  }
]
```

## STOP CONDITION
Do NOT proceed until:
- All relevant CSV datasets downloaded
- Dataset inventory complete
- Download errors documented

## OUTPUT STRUCTURE
```
data/
├── raw/
│   ├── inec/                  # INEC downloaded CSV files
│   │   ├── dataset_1.csv
│   │   └── dataset_2.csv
│   └── cgr/                   # CGR downloaded CSV files
│       ├── dataset_1.csv
│       └── dataset_2.csv
└── insightcr.db              # SQLite database

scripts/
└── scrape_datasets.py         # Scraping script

dataset_inventory.json         # Downloaded files metadata with source tracking
```

## TEMPERATE SETTING
- Temperature: 0.1 (precise, error-free output)
