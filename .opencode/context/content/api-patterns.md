# API Patterns

## REST API Design for InsightCR

### API Design Principles

#### Resource-Oriented URLs
```
GET    /api/proveedores           # List all proveedores
GET    /api/proveedores/{id}      # Get single proveedor
POST   /api/proveedores           # Create new proveedor
PUT    /api/proveedores/{id}      # Update proveedor
DELETE /api/proveedores/{id}      # Delete proveedor

GET    /api/compras               # List purchases with filters
GET    /api/compras/year/{year}   # Purchases by year
GET    /api/compras/stats         # Purchase statistics
```

### Response Formats

#### Success Response
```json
{
  "status": "success",
  "data": {
    "id": 1,
    "name": "Proveedor A",
    "total_compras": 1500000.00
  },
  "meta": {
    "page": 1,
    "total": 100
  }
}
```

#### Error Response
```json
{
  "status": "error",
  "error": {
    "code": "NOT_FOUND",
    "message": "Proveedor not found",
    "details": "No proveedor with id=999 exists"
  }
}
```

### Query Parameter Patterns
```python
@app.get("/api/compras")
def get_compras(
    year: int = None,
    category: str = None,
    proveedor_id: int = None,
    min_amount: float = None,
    max_amount: float = None,
    page: int = 1,
    per_page: int = 50
):
    """Get purchases with filtering and pagination."""
    query = "SELECT * FROM fact_compras WHERE 1=1"
    params = []
    
    if year:
        query += " AND año = ?"
        params.append(year)
    
    if category:
        query += " AND categoria_producto = ?"
        params.append(category)
    
    # Add pagination
    offset = (page - 1) * per_page
    query += " LIMIT ? OFFSET ?"
    params.extend([per_page, offset])
    
    return execute_query(query, params)
```

### Streamlit API Patterns

#### Session State Management
```python
import streamlit as st

def init_session_state():
    """Initialize session state variables."""
    if 'db_path' not in st.session_state:
        st.session_state.db_path = 'data/insightcr.db'
    
    if 'filters' not in st.session_state:
        st.session_state.filters = {}
```

#### Data Loading Pattern
```python
@st.cache_data
def load_yearly_data() -> pd.DataFrame:
    """Load yearly purchase data with caching.
    
    Returns:
        DataFrame with yearly totals.
    """
    conn = sqlite3.connect(st.session_state.db_path)
    query = """
        SELECT 
            t.año,
            COUNT(*) as num_compras,
            SUM(f.monto_adjudicado) as total
        FROM fact_compras f
        JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id
        GROUP BY t.año
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df
```

#### Chart Rendering
```python
import plotly.express as px

def render_yearly_chart(df: pd.DataFrame) -> go.Figure:
    """Render yearly purchase chart.
    
    Args:
        df: DataFrame with yearly data.
    
    Returns:
        Plotly figure.
    """
    fig = px.bar(
        df, 
        x='año', 
        y='total',
        title='Compras por Año',
        labels={'año': 'Año', 'total': 'Monto Total (CRC)'}
    )
    return fig
```

### Natural Language Query Interface

#### Query Parsing Pattern
```python
def parse_nl_query(query: str) -> dict:
    """Parse natural language to SQL components.
    
    Args:
        query: User query in Spanish.
    
    Returns:
        Dictionary with parsed filters.
    """
    result = {
        'year': None,
        'category': None,
        'aggregation': None,
        'limit': 10
    }
    
    # Extract year
    year_match = re.search(r'(\d{4})', query)
    if year_match:
        result['year'] = int(year_match.group(1))
    
    # Extract category keywords
    categories = {
        'medicamentos': 'Medicinas y productos médicos',
        'servicios': 'Servicios profesionales',
        'equipos': 'Maquinaria y equipos'
    }
    for key, value in categories.items():
        if key in query.lower():
            result['category'] = value
    
    return result
```

#### SQL Generation Pattern
```python
def generate_sql(filters: dict) -> str:
    """Generate SQL from parsed filters.
    
    Args:
        filters: Dictionary of filter values.
    
    Returns:
        SQL query string.
    """
    query = "SELECT * FROM fact_compras f "
    query += "JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id "
    query += "JOIN dim_producto p ON f.producto_id = p.producto_id "
    query += "WHERE 1=1 "
    
    if filters.get('year'):
        query += f"AND t.año = {filters['year']} "
    
    if filters.get('category'):
        query += f"AND p.categoria_producto = '{filters['category']}' "
    
    if filters.get('limit'):
        query += f"LIMIT {filters['limit']}"
    
    return query
```
