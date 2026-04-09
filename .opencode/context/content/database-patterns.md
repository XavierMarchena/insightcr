# Database Patterns

## Database Design for InsightCR

### Star Schema Design

InsightCR uses a **star schema** for the data warehouse:

```
┌─────────────────┐
│   fact_compras  │  ◄── Central fact table
└────────┬────────┘
         │
    ┌────┼────┬──────────┐
    │    │    │          │
    ▼    ▼    ▼          ▼
┌──────┐ ┌────┐ ┌────────┐ ┌─────────┐
│ dim_ │ │dim │ │ dim_   │ │ dim_    │
│tiempo│ │prod│ │proveedor│ │proc-    │
└──────┘ └────┘ └────────┘ │umento   │
                            └─────────┘
```

### Dimension Tables

#### dim_tiempo (Time Dimension)
```sql
CREATE TABLE dim_tiempo (
    tiempo_id INTEGER PRIMARY KEY AUTOINCREMENT,
    año INTEGER NOT NULL,
    mes INTEGER,
    trimestre INTEGER,
    período TEXT
);
```

#### dim_procedimiento (Procedure Dimension)
```sql
CREATE TABLE dim_procedimiento (
    procedimiento_id INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_procedimiento TEXT UNIQUE NOT NULL,
    tipo_procedimiento TEXT,
    objeto_contractual TEXT
);
```

#### dim_producto (Product Dimension)
```sql
CREATE TABLE dim_producto (
    producto_id INTEGER PRIMARY KEY AUTOINCREMENT,
    codigo_bien_servicio REAL,
    categoria_producto TEXT,
    linea INTEGER
);
```

#### dim_proveedor (Supplier Dimension)
```sql
CREATE TABLE dim_proveedor (
    proveedor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre_proveedor TEXT,
    tipo_entidad TEXT
);
```

### Fact Table

#### fact_compras (Purchases Fact)
```sql
CREATE TABLE fact_compras (
    hecho_id INTEGER PRIMARY KEY AUTOINCREMENT,
    tiempo_id INTEGER,
    procedimiento_id INTEGER,
    producto_id INTEGER,
    proveedor_id INTEGER,
    encargado_id INTEGER,
    monto_adjudicado REAL,
    numero_contrato TEXT,
    completado INTEGER DEFAULT 0,
    FOREIGN KEY (tiempo_id) REFERENCES dim_tiempo(tiempo_id),
    FOREIGN KEY (procedimiento_id) REFERENCES dim_procedimiento(procedimiento_id),
    FOREIGN KEY (producto_id) REFERENCES dim_producto(producto_id),
    FOREIGN KEY (proveedor_id) REFERENCES dim_proveedor(proveedor_id),
    FOREIGN KEY (encargado_id) REFERENCES dim_encargado(encargado_id)
);
```

### Query Patterns

#### Aggregation Queries
```python
def get_yearly_totals(conn: sqlite3.Connection) -> pd.DataFrame:
    """Get total purchases by year."""
    query = """
        SELECT 
            t.año,
            SUM(f.monto_adjudicado) as total
        FROM fact_compras f
        JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id
        GROUP BY t.año
        ORDER BY t.año
    """
    return pd.read_sql_query(query, conn)
```

#### Dimension Lookup
```python
def get_proveedor_by_id(conn: sqlite3.Connection, 
                        proveedor_id: int) -> dict:
    """Get proveedor details by ID."""
    query = "SELECT * FROM dim_proveedor WHERE proveedor_id = ?"
    cursor = conn.execute(query, (proveedor_id,))
    row = cursor.fetchone()
    return dict(row) if row else None
```

### Indexing Strategy
```sql
-- Index foreign keys for join performance
CREATE INDEX idx_fact_tiempo ON fact_compras(tiempo_id);
CREATE INDEX idx_fact_procedimiento ON fact_compras(procedimiento_id);
CREATE INDEX idx_fact_producto ON fact_compras(producto_id);
CREATE INDEX idx_fact_proveedor ON fact_compras(proveedor_id);

-- Index dimension lookups
CREATE INDEX idx_proveedor_nombre ON dim_proveedor(nombre_proveedor);
CREATE INDEX idx_procedimiento_numero ON dim_procedimiento(numero_procedimiento);
```

### Data Integrity

#### Constraints
- NOT NULL on required fields
- FOREIGN KEY for referential integrity
- UNIQUE for natural keys

#### Data Validation
```python
def validate_foreign_keys(conn: sqlite3.Connection) -> bool:
    """Validate all foreign key relationships."""
    cursor = conn.cursor()
    
    # Check orphaned records
    query = """
        SELECT COUNT(*) FROM fact_compras f
        WHERE f.tiempo_id IS NOT NULL
        AND NOT EXISTS (SELECT 1 FROM dim_tiempo t WHERE t.tiempo_id = f.tiempo_id)
    """
    cursor.execute(query)
    orphaned = cursor.fetchone()[0]
    
    return orphaned == 0
```

### Database Connection Pattern
```python
import sqlite3
from contextlib import contextmanager

@contextmanager
def get_connection(db_path: str):
    """Get database connection with FK support."""
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
    finally:
        conn.close()
```
