# InsightCR Requirements

## Functional Requirements

### FR-001: Data Import
**Priority:** Must Have  
**Description:** System must import procurement data from CSV files exported from INEC open data portal.

**Acceptance Criteria:**
- [ ] Accept CSV files with standard columns (NUMERO_PROCEDIMIENTO, MONTO_ADJUDICADO, PROVEEDOR_ADJU, etc.)
- [ ] Handle encoding detection automatically (UTF-8, Windows-1252)
- [ ] Validate data format before import
- [ ] Support files with 100,000+ records
- [ ] Auto-discover CSV files in data/raw/ directory
- [ ] Process multiple CSV files from different datasets

### FR-002: Data Transformation
**Priority:** Must Have  
**Description:** System must clean and transform raw data.

**Acceptance Criteria:**
- [ ] Parse monetary values from string to numeric
- [ ] Extract year from procedure numbers
- [ ] Categorize products by code (first digit)
- [ ] Categorize procedure types (LP, LA, CD)

### FR-003: Star Schema Storage
**Priority:** Must Have  
**Description:** System must store data in normalized star schema.

**Acceptance Criteria:**
- [ ] Create dimension tables: tiempo, procedimiento, producto, proveedor, encargado
- [ ] Create fact table: fact_compras
- [ ] Establish foreign key relationships
- [ ] Support efficient analytical queries

### FR-004: Dashboard Visualization
**Priority:** Must Have  
**Description:** System must display interactive charts and visualizations.

**Acceptance Criteria:**
- [ ] Show purchases by year (bar chart)
- [ ] Show purchases by category (pie chart)
- [ ] Show top suppliers (table)
- [ ] Allow filtering by year
- [ ] Display summary statistics

### FR-005: Natural Language Query
**Priority:** Should Have  
**Description:** System must interpret Spanish queries and generate SQL.

**Acceptance Criteria:**
- [ ] Parse simple Spanish queries ("compras por año")
- [ ] Generate appropriate SQL queries
- [ ] Display results in readable format
- [ ] Handle unknown queries gracefully

### FR-006: Export Functionality
**Priority:** Could Have  
**Description:** System must allow exporting query results.

**Acceptance Criteria:**
- [ ] Export to CSV format
- [ ] Export to Excel format
- [ ] Include column headers

### FR-007: Automated Data Acquisition
**Priority:** Should Have  
**Description:** System must automatically browse INEC open data portal and download available CSV datasets.

**Acceptance Criteria:**
- [ ] Browse https://datosabiertos.inec.cr/es/search using Playwright
- [ ] Discover all available CSV datasets
- [ ] Download CSV files to data/raw/ directory
- [ ] Handle pagination and infinite scroll
- [ ] Create dataset inventory with metadata
- [ ] Retry failed downloads gracefully

## Non-Functional Requirements

### Performance
- Dashboard must load within 3 seconds
- ETL process must handle 100K records in under 60 seconds

### Usability
- Interface in Spanish
- Responsive design
- Clear error messages

### Compatibility
- Python 3.11+
- Windows and Linux support
- SQLite database (no external DB required)

### Security
- No hardcoded credentials
- Input sanitization for SQL queries
