# InsightCR Database Schema

## Star Schema Overview

InsightCR uses a **star schema** data warehouse design with one fact table and five dimension tables.

## Entity Relationship Diagram

```
┌─────────────────────┐     ┌──────────────────────┐
│    dim_tiempo       │     │   fact_compras       │
├─────────────────────┤     ├──────────────────────┤
│ tiempo_id (PK)      │◄────│ tiempo_id (FK)       │
│ año                 │     │ procedimiento_id(FK) │
│ mes                 │     │ producto_id (FK)     │
│ trimestre           │     │ proveedor_id (FK)    │
│ período             │     │ encargado_id (FK)    │
└─────────────────────┘     │ monto_adjudicado     │
                            │ numero_contrato      │
┌─────────────────────┐     │ completado           │
│dim_procedimiento   │     └──────────────────────┘
├─────────────────────┤             ▲
│procedimiento_id(PK)│             │
│numero_procedimiento│     ┌──────┼──────┬──────────┐
│tipo_procedimiento  │     │      │      │          │
│objeto_contractual   │     ▼      ▼      ▼          ▼
└─────────────────────┘   ┌────┐ ┌─────┐ ┌────────┐ ┌──────────┐
                         │dim_│ │dim_ │ │ dim_   │ │ dim_     │
┌─────────────────────┐   │prod│ │proc │ │proveedor│ │encargado │
│    dim_producto    │   │uct │ │umen │ │        │ │          │
├─────────────────────┤   │o   │ │to   │ │        │ │          │
│ producto_id (PK)    │   └────┘ └─────┘ └────────┘ └──────────┘
│ codigo_bien_servicio│
│ categoria_producto  │
│ linea               │
└─────────────────────┘
```

## Dimension Tables

### dim_tiempo (Time Dimension)
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| tiempo_id | INTEGER | PK, AUTOINCREMENT | Surrogate key |
| año | INTEGER | NOT NULL | Year (2016-2021) |
| mes | INTEGER | | Month (1-12) |
| trimestre | INTEGER | | Quarter (1-4) |
| período | TEXT | | Period string |

### dim_procedimiento (Procedure Dimension)
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| procedimiento_id | INTEGER | PK, AUTOINCREMENT | Surrogate key |
| numero_procedimiento | TEXT | UNIQUE | Procedure number |
| tipo_procedimiento | TEXT | | LP/LA/CD type |
| objeto_contractual | TEXT | | Contract description |

### dim_producto (Product Dimension)
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| producto_id | INTEGER | PK, AUTOINCREMENT | Surrogate key |
| codigo_bien_servicio | REAL | | UNSPSC code |
| categoria_producto | TEXT | | Category name |
| linea | INTEGER | | Product line |

### dim_proveedor (Supplier Dimension)
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| proveedor_id | INTEGER | PK, AUTOINCREMENT | Surrogate key |
| nombre_proveedor | TEXT | | Company name |
| tipo_entidad | TEXT | | Entity type (SA, LTDA) |

### dim_encargado (Officer Dimension)
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| encargado_id | INTEGER | PK, AUTOINCREMENT | Surrogate key |
| nombre_encargado | TEXT | | Officer name |

## Fact Table

### fact_compras (Purchases Fact)
| Column | Type | Constraints | Description |
|--------|------|-------------|-------------|
| hecho_id | INTEGER | PK, AUTOINCREMENT | Surrogate key |
| tiempo_id | INTEGER | FK → dim_tiempo | Time dimension |
| procedimiento_id | INTEGER | FK → dim_procedimiento | Procedure dimension |
| producto_id | INTEGER | FK → dim_producto | Product dimension |
| proveedor_id | INTEGER | FK → dim_proveedor | Supplier dimension |
| encargado_id | INTEGER | FK → dim_encargado | Officer dimension |
| monto_adjudicado | REAL | | Awarded amount (CRC) |
| numero_contrato | TEXT | | Contract number |
| completado | INTEGER | | Completion flag (0/1) |

## Indexes

```sql
CREATE INDEX idx_fact_tiempo ON fact_compras(tiempo_id);
CREATE INDEX idx_fact_procedimiento ON fact_compras(procedimiento_id);
CREATE INDEX idx_fact_producto ON fact_compras(producto_id);
CREATE INDEX idx_fact_proveedor ON fact_compras(proveedor_id);
CREATE INDEX idx_proveedor_nombre ON dim_proveedor(nombre_proveedor);
CREATE INDEX idx_procedimiento_numero ON dim_procedimiento(numero_procedimiento);
```

## Sample Queries

### Total by Year
```sql
SELECT 
    t.año,
    COUNT(*) as num_compras,
    SUM(f.monto_adjudicado) as total
FROM fact_compras f
JOIN dim_tiempo t ON f.tiempo_id = t.tiempo_id
GROUP BY t.año
ORDER BY t.año;
```

### Top Suppliers
```sql
SELECT 
    p.nombre_proveedor,
    SUM(f.monto_adjudicado) as total
FROM fact_compras f
JOIN dim_proveedor p ON f.proveedor_id = p.proveedor_id
GROUP BY p.nombre_proveedor
ORDER BY total DESC
LIMIT 10;
```

### Purchases by Category
```sql
SELECT 
    pr.categoria_producto,
    COUNT(*) as num_compras,
    SUM(f.monto_adjudicado) as total
FROM fact_compras f
JOIN dim_producto pr ON f.producto_id = pr.producto_id
GROUP BY pr.categoria_producto;
```
