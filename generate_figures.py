#!/usr/bin/env python3
"""
Generate diagrams for InsightCR
Creates PNG images from Mermaid diagrams using the mermaid CLI
"""

import os
import subprocess
import sys

# Paths
FIGURES_DIR = os.path.join(os.path.dirname(__file__), 'figures')
MMD_FILE = os.path.join(FIGURES_DIR, 'architecture.mmd')

def create_mermaid_diagrams():
    """Creates PNG images from Mermaid diagrams"""
    
    # Check if mermaid CLI is installed
    try:
        subprocess.run(['mmdc', '--version'], capture_output=True, check=True)
    except:
        print("Mermaid CLI not found. Installing...")
        try:
            # Try installing mermaid-cli via npm
            subprocess.run(['npm', 'install', '-g', '@mermaid-js/mermaid-cli'], check=True)
        except:
            print("Could not install mermaid CLI. Creating placeholder diagrams.")
            return False
    
    # Architecture diagram
    architecture_mmd = """flowchart TB
    subgraph Sources["Fuentes de Datos"]
        CSV[("CSV Datos<br/>Abiertos INEC")]
    end
    
    subgraph ETL["Capa ETL"]
        E[Extracci&#243;n]
        T[Transformaci&#243;n]
        L[Carga]
    end
    
    subgraph DW["Data Warehouse<br/>Esquema de Estrella"]
        subgraph Facts["Tabla de Hechos"]
            FC[fact_compras]
        end
        
        subgraph Dims["Tablas de Dimensiones"]
            DT[dim_tiempo]
            DP[dim_procedimiento]
            DProd[dim_producto]
            DPr[dim_proveedor]
            DE[dim_encargado]
        end
    end
    
    subgraph App["Capa de Aplicaci&#243;n"]
        Dashboard[("Dashboard<br/>Streamlit")]
        NLQ[("Consulta NL<br/>LLM")]
    end
    
    CSV --> E
    E --> T
    T --> L
    L --> DW
    
    FC --- DT
    FC --- DP
    FC --- DProd
    FC --- DPr
    FC --- DE
    
    DW --> Dashboard
    DW --> NLQ
    
    style FC fill:#f9f,stroke:#333,stroke-width:2px
    style DT fill:#bbf,stroke:#333
    style DP fill:#bbf,stroke:#333
    style DProd fill:#bbf,stroke:#333
    style DPr fill:#bbf,stroke:#333
    style DE fill:#bbf,stroke:#333
"""
    
    # Create architecture diagram
    with open(os.path.join(FIGURES_DIR, 'architecture_temp.mmd'), 'w', encoding='utf-8') as f:
        f.write(architecture_mmd)
    
    try:
        subprocess.run([
            'mmdc',
            '-i', os.path.join(FIGURES_DIR, 'architecture_temp.mmd'),
            '-o', os.path.join(FIGURES_DIR, 'architecture_diagram.png'),
            '-w', '1200',
            '-H', '800'
        ], check=True)
        print("Architecture diagram created!")
    except Exception as e:
        print(f"Could not create architecture diagram: {e}")
    
    # Star schema diagram
    schema_mmd = """erDiagram
    FACT_COMpras {
        int hecho_id PK
        int tiempo_id FK
        int procedimiento_id FK
        int producto_id FK
        int proveedor_id FK
        int encargado_id FK
        float monto_adjudicado
        string numero_contrato
        bool completado
    }
    
    DIM_TIEMPO {
        int tiempo_id PK
        int anio
        int mes
        int trimestre
        string periodo
    }
    
    DIM_PROCEDIMIENTO {
        int procedimiento_id PK
        string numero_procedimiento
        string tipo_procedimiento
        string objeto_contractual
    }
    
    DIM_PRODUCTO {
        int producto_id PK
        float codigo_bien_servicio
        string categoria_producto
        int linea
    }
    
    DIM_PROVEEDOR {
        int proveedor_id PK
        string nombre_proveedor
        string tipo_entidad
    }
    
    DIM_ENCARGADO {
        int encargado_id PK
        string nombre_encargado
    }
    
    FACT_COMpras }|--|| DIM_TIEMPO : "tiempo_id"
    FACT_COMpras }|--|| DIM_PROCEDIMIENTO : "procedimiento_id"
    FACT_COMpras }|--|| DIM_PRODUCTO : "producto_id"
    FACT_COMpras }|--|| DIM_PROVEEDOR : "proveedor_id"
    FACT_COMpras }|--|| DIM_ENCARGADO : "encargado_id"
"""
    
    with open(os.path.join(FIGURES_DIR, 'schema_temp.mmd'), 'w', encoding='utf-8') as f:
        f.write(schema_mmd)
    
    try:
        subprocess.run([
            'mmdc',
            '-i', os.path.join(FIGURES_DIR, 'schema_temp.mmd'),
            '-o', os.path.join(FIGURES_DIR, 'star_schema_diagram.png'),
            '-w', '1000',
            '-H', '600'
        ], check=True)
        print("Schema diagram created!")
    except Exception as e:
        print(f"Could not create schema diagram: {e}")
    
    # Clean up temp files
    for temp_file in ['architecture_temp.mmd', 'schema_temp.mmd']:
        try:
            os.remove(os.path.join(FIGURES_DIR, temp_file))
        except:
            pass

def create_simple_diagrams():
    """Create simple PNG diagrams using PIL as fallback"""
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Architecture diagram (simplified)
        img = Image.new('RGB', (1200, 800), color='white')
        draw = ImageDraw.Draw(img)
        
        # Title
        draw.text((500, 30), "InsightCR - Arquitectura del Sistema", fill='black')
        
        # Boxes
        boxes = [
            (100, 100, 300, 150, "Fuentes de Datos\nCSV INEC"),
            (450, 100, 750, 150, "Capa ETL\nExtraccion-Transformacion-Carga"),
            (100, 300, 300, 500, "Data Warehouse\nEsquema de Estrella"),
            (450, 300, 750, 500, "Capa de Aplicacion\nDashboard + NL Query"),
        ]
        
        for x1, y1, x2, y2, text in boxes:
            draw.rectangle([x1, y1, x2, y2], outline='black', width=2)
            draw.text((x1+20, y1+30), text, fill='black')
        
        # Arrows
        arrows = [
            ((350, 125), (450, 125)),
            ((600, 200), (600, 300)),
            ((200, 500), (450, 400)),
        ]
        
        for start, end in arrows:
            draw.line([start, end], fill='blue', width=2)
        
        img.save(os.path.join(FIGURES_DIR, 'architecture_diagram.png'))
        print("Simple architecture diagram created!")
        
    except ImportError:
        print("PIL not available, skipping simple diagrams")

if __name__ == "__main__":
    create_mermaid_diagrams()
    create_simple_diagrams()
