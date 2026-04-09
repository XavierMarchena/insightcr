#!/usr/bin/env python3
"""
Scrape Datasets - INEC Data Portal Browser Automation

This script uses Playwright to browse the INEC open data portal and
download all available CSV datasets.

Usage:
    python scripts/scrape_datasets.py
    python scripts/scrape_datasets.py --query "contrataciones"
    python scripts/scrape_datasets.py --output ./data/raw
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeout
except ImportError:
    print("Error: Playwright not installed.")
    print("Install with: pip install playwright && playwright install chromium")
    sys.exit(1)

try:
    import requests
except ImportError:
    print("Error: requests not installed.")
    print("Install with: pip install requests")
    sys.exit(1)


class INECScraper:
    """Scraper for INEC open data portal."""

    BASE_URL = "https://datosabiertos.inec.cr"
    SEARCH_URL = f"{BASE_URL}/es/search"

    def __init__(self, output_dir: str = "data/raw", headless: bool = True):
        """Initialize scraper.
        
        Args:
            output_dir: Directory to save downloaded files.
            headless: Run browser in headless mode.
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def __enter__(self):
        """Start browser context."""
        self.playwright = sync_playwright().start()
        self.browser = self.playwright.chromium.launch(headless=self.headless)
        self.context = self.browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            )
        )
        self.page = self.context.new_page()
        self.page.set_default_timeout(30000)
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Clean up browser."""
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()

    def navigate(self, url: str) -> bool:
        """Navigate to URL with error handling.
        
        Args:
            url: Target URL.
        
        Returns:
            True if navigation successful.
        """
        try:
            self.page.goto(url)
            self.page.wait_for_load_state("networkidle")
            return True
        except PlaywrightTimeout:
            print(f"Timeout loading: {url}")
            return False
        except Exception as e:
            print(f"Error navigating to {url}: {e}")
            return False

    def search_datasets(self, query: str = "") -> list:
        """Search for datasets.
        
        Args:
            query: Search query string.
        
        Returns:
            List of dataset URLs.
        """
        search_url = f"{self.SEARCH_URL}?s={query}" if query else self.SEARCH_URL
        
        if not self.navigate(search_url):
            return []
        
        dataset_urls = []
        
        # Wait for results
        try:
            self.page.wait_for_selector("a[href*='/dataset/']", timeout=10000)
        except PlaywrightTimeout:
            print("No datasets found or page took too long to load")
            return []
        
        # Extract dataset links
        links = self.page.query_selector_all("a[href*='/dataset/']")
        
        for link in links:
            url = link.get_attribute('href')
            if url:
                # Convert relative URLs to absolute
                if not url.startswith('http'):
                    url = self.BASE_URL + url
                if url not in dataset_urls:
                    dataset_urls.append(url)
        
        return dataset_urls

    def scroll_for_more(self, max_scrolls: int = 10) -> list:
        """Scroll to load more results.
        
        Args:
            max_scrolls: Maximum scroll iterations.
        
        Returns:
            List of dataset URLs.
        """
        dataset_urls = []
        last_count = 0
        
        for _ in range(max_scrolls):
            # Extract current page datasets
            links = self.page.query_selector_all("a[href*='/dataset/']")
            
            for link in links:
                url = link.get_attribute('href')
                if url:
                    # Convert relative URLs to absolute
                    if not url.startswith('http'):
                        url = self.BASE_URL + url
                    if url not in dataset_urls:
                        dataset_urls.append(url)
            
            # Check if new content loaded
            if len(dataset_urls) == last_count:
                break
            
            last_count = len(dataset_urls)
            
            # Scroll down
            self.page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
            self.page.wait_for_timeout(2000)
        
        return dataset_urls

    def extract_dataset_info(self, dataset_url: str) -> dict:
        """Extract metadata from dataset page.
        
        Args:
            dataset_url: URL of dataset page.
        
        Returns:
            Dictionary with metadata.
        """
        info = {
            'url': dataset_url,
            'title': None,
            'description': None,
            'format': None,
            'updated_date': None,
            'download_url': None,
            'file_path': None,
            'downloaded_at': None,
            'error': None
        }
        
        if not self.navigate(dataset_url):
            info['error'] = 'Failed to load page'
            return info
        
        try:
            # Extract title
            title_elem = self.page.query_selector("h1")
            if title_elem:
                info['title'] = title_elem.inner_text().strip()
            
            # Extract description
            desc_elem = self.page.query_selector("div[class*='description'], .notes, div.notes")
            if desc_elem:
                info['description'] = desc_elem.inner_text().strip()[:500]
            
            # Extract format and download URL
            csv_selectors = [
                "a[href$='.csv']",
                "a[href*='format=csv']",
                "a:has-text('CSV')",
                "a[download*='csv']"
            ]
            
            for selector in csv_selectors:
                elem = self.page.query_selector(selector)
                if elem:
                    href = elem.get_attribute('href')
                    if href:
                        info['download_url'] = href if href.startswith('http') else f"{self.BASE_URL}{href}"
                        info['format'] = 'CSV'
                        break
            
            # Extract update date
            date_elem = self.page.query_selector("date, time, span[class*='date'], *[class*='updated']")
            if date_elem:
                info['updated_date'] = date_elem.inner_text().strip()
        
        except Exception as e:
            info['error'] = str(e)
        
        return info

    def download_file(self, url: str, filename: str) -> Optional[str]:
        """Download file from URL.
        
        Args:
            url: Download URL.
            filename: Filename to save as.
        
        Returns:
            Path to downloaded file or None.
        """
        try:
            output_path = self.output_dir / filename
            
            response = requests.get(url, timeout=120, stream=True)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return str(output_path)
        
        except Exception as e:
            print(f"Download error: {e}")
            return None

    def scrape(self, query: str = "", max_datasets: int = 50) -> list:
        """Run complete scraping workflow.
        
        Args:
            query: Search query.
            max_datasets: Maximum datasets to download.
        
        Returns:
            List of downloaded dataset metadata.
        """
        print(f"Searching for datasets: '{query}'")
        
        # Get dataset URLs
        dataset_urls = self.search_datasets(query)
        print(f"Found {len(dataset_urls)} dataset links")
        
        if not dataset_urls:
            print("No datasets found")
            return []
        
        # Scroll for more results
        all_urls = self.scroll_for_more(max_scrolls=5)
        dataset_urls = list(set(dataset_urls + all_urls))
        print(f"Total dataset URLs after scrolling: {len(dataset_urls)}")
        
        # Limit to max_datasets
        dataset_urls = dataset_urls[:max_datasets]
        
        downloaded = []
        
        # Process each dataset
        for i, url in enumerate(dataset_urls):
            print(f"\n[{i+1}/{len(dataset_urls)}] Processing: {url}")
            
            # Extract metadata
            info = self.extract_dataset_info(url)
            
            if info.get('download_url'):
                # Generate filename
                title = info.get('title') or f'dataset_{i}'
                safe_title = "".join(c for c in str(title) if c.isalnum() or c in (' ', '-', '_')).strip()
                filename = f"{safe_title[:50]}.csv"
                
                # Download file
                file_path = self.download_file(info['download_url'], filename)
                
                if file_path:
                    info['file_path'] = file_path
                    info['downloaded_at'] = datetime.now().isoformat()
                    print(f"  Downloaded: {filename}")
                else:
                    info['error'] = 'Download failed'
            else:
                info['error'] = 'No CSV download URL found'
                print(f"  No CSV download available")
            
            downloaded.append(info)
        
        return downloaded


def save_inventory(downloaded: list, output_path: str = "dataset_inventory.json") -> None:
    """Save download inventory to JSON.
    
    Args:
        downloaded: List of downloaded dataset metadata.
        output_path: Path to save JSON.
    """
    inventory = {
        'scraped_at': datetime.now().isoformat(),
        'total_datasets': len(downloaded),
        'successful': sum(1 for d in downloaded if d.get('file_path')),
        'failed': sum(1 for d in downloaded if d.get('error')),
        'datasets': downloaded
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(inventory, f, indent=2, ensure_ascii=False)
    
    print(f"\nInventory saved to: {output_path}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="Scrape CSV datasets from INEC open data portal"
    )
    parser.add_argument(
        '--query', '-q',
        default='',
        help='Search query for filtering datasets'
    )
    parser.add_argument(
        '--output', '-o',
        default='data/raw',
        help='Output directory for downloaded files'
    )
    parser.add_argument(
        '--max', '-m',
        type=int,
        default=50,
        help='Maximum datasets to download'
    )
    parser.add_argument(
        '--visible',
        action='store_true',
        help='Run browser in visible mode (not headless)'
    )
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("INEC Data Portal Scraper")
    print("=" * 60)
    
    with INECScraper(
        output_dir=args.output,
        headless=not args.visible
    ) as scraper:
        downloaded = scraper.scrape(
            query=args.query,
            max_datasets=args.max
        )
    
    if downloaded:
        save_inventory(downloaded)
        print(f"\nSuccessfully downloaded {sum(1 for d in downloaded if d.get('file_path'))} datasets")
    else:
        print("\nNo datasets downloaded")
        sys.exit(1)


if __name__ == "__main__":
    main()
