# InsightCR Business Context

## Project Overview

**InsightCR** is a data analysis platform for Costa Rica's National Institute of Statistics and Census (INEC) procurement data. The platform enables government officials, analysts, and citizens to explore public procurement information.

## Business Objectives

1. **Transparency** - Make government procurement data accessible to citizens
2. **Analysis** - Enable data-driven decision making
3. **Efficiency** - Provide fast, interactive data exploration
4. **Education** - Help users understand procurement patterns

## Data Source

**INEC Costa Rica - Open Data Portal**
- URL: https://datosabiertos.gob.go.cr/
- Dataset: Historical procurement contracts
- Format: CSV files
- Time Period: 2016-2021 (initial)
- Records: ~150,000+ transactions

## Key Entities

### Procedimientos (Procedures)
- **Licitación Pública (LP)** - Public bidding (>₵15M)
- **Licitación Abreviada (LA)** - Abbreviated bidding (₵5M-₵15M)
- **Compra Directa (CD)** - Direct purchase (<₵5M)

### Proveedores (Suppliers)
- Companies that win government contracts
- Types: Sociedad Anónima, Limitada, Individuo

### Productos (Products)
- Classified by UNSPSC codes
- Categories: Agriculture, Machinery, Electronics, Office, Medical, Services, Transport

### Montos (Amounts)
- In Costa Rican Colones (CRC)
- Range: ₵10,000 to ₵5,000,000,000+

## User Personas

1. **Analista de Proveedurías** - Procurement analyst needing reports
2. **Director de Área** - Department head wanting summaries
3. **Ciudadano** - Citizen interested in government spending
4. **Auditor** - External auditor reviewing contracts

## Constraints

1. **Local-Only** - No cloud deployment required
2. **Offline Capable** - Must work without internet
3. **Spanish Interface** - Primary language is Spanish
4. **No External DB** - SQLite for simplicity

## Technical Stack

- Python 3.11+
- Streamlit (UI)
- Pandas (Data processing)
- Plotly (Visualizations)
- SQLite (Database)
