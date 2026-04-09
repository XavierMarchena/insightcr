# Scrape Datasets Command

## Trigger
`/scrape-datasets [source] [search-query]`

## Description
Invokes the Data Acquisition Agent to browse open data portals (INEC, CGR) and gather multiple CSV datasets using Playwright/Chrome MCP.

## Execution

### Agent
- **Agent**: data-acquisition-agent
- **Role**: Browse open data portals, download CSV datasets

### Supported Sources
| Source | Portal URL |
|--------|------------|
| INEC | https://datosabiertos.inec.cr/es/search?s= |
| CGR | https://www.cgr.go.cr/01-da-cgr-menu.html |

### Input
- Source (optional, defaults to all): inec, cgr
- Search query (optional, for INEC only)

### Dependencies
- Playwright Python package: `pip install playwright`
- Chrome/Chromium browser
- Chrome MCP server running

### Output
```
data/
├── raw/
│   ├── inec/                 # INEC datasets
│   │   ├── [dataset_1].csv
│   │   └── [dataset_2].csv
│   └── cgr/                  # CGR datasets
│       ├── [dataset_1].csv
│       └── [dataset_2].csv
└── insightcr.db              # SQLite database (after ETL)

dataset_inventory.json         # Download metadata with source tracking
```

## Quality Gate
- [ ] All available CSV datasets discovered (INEC + CGR)
- [ ] Files downloaded to source-specific subdirectories (data/raw/inec/, data/raw/cgr/)
- [ ] Dataset inventory created with source tracking
- [ ] Download errors handled gracefully

## Usage
```
# Scrape from all sources
/scrape-datasets

# Scrape from specific source
/scrape-datasets inec
/scrape-datasets cgr

# Scrape INEC with specific search query
/scrape-datasets inec "contrataciones"
/scrape-datasets inec "compras"
```

## Prerequisites
- Playwright installed: `pip install playwright`
- Playwright browsers installed: `playwright install chromium`
- Chrome MCP server running (optional)

## Manual Execution
```bash
# Install dependencies
pip install playwright
playwright install chromium

# Run scraping script
python scripts/scrape_datasets.py
```

## Next Step
After completion, use `/implement-feature` to update ETL process for multiple datasets.
