#!/usr/bin/env python3
"""
InsightCR - ETL Process (Multi-Dataset)
Extracción, Transformación y Carga de datos de compras del INEC
Procesa múltiples archivos CSV desde data/raw/
"""

import pandas as pd
import numpy as np
import sqlite3
import os
import re
import glob
from datetime import datetime
import chardet
from pathlib import Path
from typing import Optional

# Configuration
DATA_DIR = Path(__file__).parent.parent / 'data'
RAW_DIR = DATA_DIR / 'raw'
DB_PATH = DATA_DIR / 'insightcr.db'


def discover_csv_files() -> list:
    """Discover all CSV files in data/raw/ directory and subdirectories.
    
    Returns:
        List of CSV file paths with source group information.
    """
    csv_files = []
    
    # Look in subdirectories (inec/, cgr/, etc.)
    for subdir in RAW_DIR.iterdir():
        if subdir.is_dir():
            source_group = subdir.name.lower()  # e.g., 'inec', 'cgr'
            
            # First check for CSV files directly in the subdirectory
            csv_files_in_dir = list(subdir.glob('*.csv'))
            for f in csv_files_in_dir:
                csv_files.append({
                    'path': f,
                    'name': f.name,
                    'source_group': source_group
                })
            
            # Also check sub-subdirectories (e.g., cgr/cp/, cgr/djb/)
            for sub_subdir in subdir.iterdir():
                if sub_subdir.is_dir():
                    csv_in_subdir = list(sub_subdir.glob('*.csv'))
                    for f in csv_in_subdir:
                        csv_files.append({
                            'path': f,
                            'name': f.name,
                            'source_group': source_group
                        })
    
    # Also check root of raw/ for any loose CSV files
    csv_files_root = list(RAW_DIR.glob('*.csv'))
    for f in csv_files_root:
        csv_files.append({
            'path': f,
            'name': f.name,
            'source_group': 'otros'  # Default group for root files
        })
    
    print(f"Descubiertos {len(csv_files)} archivos CSV:")
    for f in csv_files:
        print(f"  - [{f['source_group']}] {f['name']}")
    return csv_files


def detect_delimiter(file_path: str) -> str:
    """Detect CSV delimiter by checking first line.
    
    Args:
        file_path: Path to CSV file.
    
    Returns:
        Delimiter character (',' or ';').
    """
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        first_line = f.readline()
    
    if ';' in first_line:
        return ';'
    return ','


def detect_encoding(file_path: str) -> str:
    """Detect file encoding.
    
    Args:
        file_path: Path to file.
    
    Returns:
        Detected encoding.
    """
    with open(file_path, 'rb') as f:
        raw_data = f.read(100000)
        result = chardet.detect(raw_data)
        return result['encoding'] or 'utf-8'


def extract_data(csv_path: Path) -> pd.DataFrame:
    """Extract data from CSV file.
    
    Args:
        csv_path: Path to CSV file.
    
    Returns:
        DataFrame with extracted data.
    """
    encoding = detect_encoding(str(csv_path))
    delimiter = detect_delimiter(str(csv_path))
    
    print(f"  Encoding: {encoding}, Delimiter: '{delimiter}'")
    
    try:
        df = pd.read_csv(
            csv_path,
            encoding=encoding,
            delimiter=delimiter,
            low_memory=False,
            on_bad_lines='skip'
        )
    except Exception as e:
        print(f"  Error al leer {csv_path.name}: {e}")
        return pd.DataFrame()
    
    print(f"  Registros: {len(df)}")
    # Handle encoding issues when printing column names
    cols = [c.encode('ascii', 'replace').decode('ascii') if isinstance(c, str) else str(c) for c in df.columns]
    print(f"  Columnas: {cols}")
    
    return df


def clean_text(text) -> Optional[str]:
    """Clean and normalize text with encoding handling.
    
    Args:
        text: Text to clean.
    
    Returns:
        Cleaned text or None.
    """
    if pd.isna(text):
        return None
    text = str(text).strip()
    
    replacements = {
        'Ã¡': 'á', 'Ã©': 'é', 'Ã­': 'í', 'Ã³': 'ó', 'Ãº': 'ú',
        'Ã±': 'ñ', 'Ã': 'Á', 'Ã‰': 'É', 'Ã': 'Í', 'Ã"': 'Ó', 'Ãš': 'Ú', 'Ã"': 'Ñ',
        'Ã': 'á', 'Ã©': 'é', 'Ã­': 'í', 'Ã³': 'ó', 'Ãº': 'ú',
    }
    for old, new in replacements.items():
        text = text.replace(old, new)
    
    return text if text else None


def parse_monto(monto_str) -> Optional[float]:
    """Convert amount string to number.
    
    Handles Spanish format (comma as decimal separator, period as thousands).
    Examples:
    - "CRC 1,234,567.89" -> 1234567.89 (US format)
    - "CRC 1.234.567,89" -> 1234567.89 (Spanish format)
    - "CRC 6963066,72" -> 6963066.72 (Spanish with decimals)
    - "CRC 1399970726,71" -> 1399970726.71 (Spanish with decimals)
    
    Args:
        monto_str: Amount string.
    
    Returns:
        Float value or None.
    """
    if pd.isna(monto_str):
        return None
    
    monto_str = str(monto_str).strip()
    # Remove CRC prefix
    monto_str = monto_str.replace('CRC', '').strip()
    
    if not monto_str:
        return None
    
    # Spanish format: comma is decimal, period is thousands
    # But some files use comma as thousands (inconsistent)
    
    # Strategy: if comma is followed by exactly 2 digits at end, it's decimal
    # Otherwise, treat comma as thousands separator
    
    if ',' in monto_str:
        # Check if comma is at the end with 2 digits (decimal)
        if monto_str.endswith(',') or monto_str.endswith(', '):
            # Trailing comma, remove it
            monto_str = monto_str.rstrip(',').rstrip(' ')
        else:
            # Check pattern: comma followed by 2 digits at end
            import re
            # Match patterns like ",XX" at end (exactly 2 digits after comma)
            match = re.search(r',(\d{1,2})$', monto_str)
            if match:
                # This is likely a decimal separator
                monto_str = monto_str.replace(',', '.')
            else:
                # Comma is thousands separator, remove all commas
                monto_str = monto_str.replace(',', '')
    else:
        # No comma - check if there's a period that's being used as decimal
        # but might also be part of thousands (unlikely in Spanish)
        pass
    
    # At this point, should only have digits and maybe one period (decimal)
    try:
        return float(monto_str) if monto_str else None
    except (ValueError, TypeError):
        return None


def extract_year_from_procedure(num_procedimiento) -> Optional[int]:
    """Extract year from procedure number.
    
    Args:
        num_procedimiento: Procedure number.
    
    Returns:
        Year as integer or None.
    """
    if pd.isna(num_procedimiento):
        return None
    num_str = str(num_procedimiento).strip()
    match = re.match(r'^(\d{4})', num_str)
    if match:
        return int(match.group(1))
    return None


def categorize_product(cod_bien_servicio) -> str:
    """Categorize product by UNSPSC code first digit.
    
    Args:
        cod_bien_servicio: Product code.
    
    Returns:
        Category name.
    """
    if pd.isna(cod_bien_servicio):
        return 'Otros'
    
    try:
        cod = int(float(cod_bien_servicio))
        first_digit = int(str(cod)[0])
        
        categories = {
            1: 'Agricultura y productos agrícolas',
            2: 'Maquinaria y equipos',
            3: 'Equipos electrónicos y de telecomunicaciones',
            4: 'Equipos de oficina y computación',
            5: 'Muebles y accesorios',
            6: 'Medicinas y productos médicos',
            7: 'Servicios de mantenimiento y reparación',
            8: 'Servicios profesionales y administrativos',
            9: 'Transporte y servicios relacionados'
        }
        return categories.get(first_digit, 'Otros')
    except (ValueError, TypeError):
        return 'Otros'


def categorize_procedure_type(procedimiento) -> str:
    """Categorize procedure type (LP/LA/CD).
    
    Args:
        procedimiento: Procedure identifier.
    
    Returns:
        Procedure type.
    """
    if pd.isna(procedimiento):
        return 'Desconocido'
    proc_str = str(procedimiento).upper()
    if 'LA' in proc_str:
        return 'Licitación Abreviada'
    elif 'CD' in proc_str:
        return 'Compra Directa'
    elif 'LP' in proc_str:
        return 'Licitación Pública'
    return 'Otro'


def transform_cgr_data(df: pd.DataFrame, source_file: str) -> pd.DataFrame:
    """Transform CGR-specific data with business rules.
    
    Handles CGR CSV formats which have different column names than INEC.
    
    Args:
        df: Input DataFrame from CGR source.
        source_file: Source filename.
    
    Returns:
        Transformed DataFrame with standardized columns.
    """
    df_transformed = pd.DataFrame()
    
    # Find columns by position/index rather than name (due to encoding issues)
    # CGR CSV columns: 0=Año, 1=Institución, 3=Número de Procedimiento, 
    #                  4=Tipo de procedimiento, 5=Objeto contractual, 8-9=Monto
    
    # Try to find year column (index 0 usually)
    if len(df.columns) > 0:
        # Column 0 is typically "Año"
        year_col = df.iloc[:, 0]
        # Convert to numeric, handling any string format
        try:
            df_transformed['AÑO'] = pd.to_numeric(year_col, errors='coerce')
        except:
            df_transformed['AÑO'] = None
    
    # Column 1 is usually institución
    if len(df.columns) > 1:
        df_transformed['ENCARGADO_PROVEDURIA'] = df.iloc[:, 1].apply(clean_text)
    
    # Column 3 is usually número de procedimiento
    if len(df.columns) > 3:
        df_transformed['NUMERO_PROCEDIMIENTO'] = df.iloc[:, 3].astype(str)
    
    # Column 4 is tipo de procedimiento
    if len(df.columns) > 4:
        tipo_proc = df.iloc[:, 4].astype(str).apply(categorize_procedure_type)
        df_transformed['TIPO_PROCEDIMIENTO'] = tipo_proc
    
    # Column 5 is objeto contractual
    if len(df.columns) > 5:
        df_transformed['OBJETO_CONTRACTUAL'] = df.iloc[:, 5].apply(clean_text)
    
    # Column 8 or 9 is monto adjudicado (take the first one available)
    monto_col = None
    for idx in [8, 9]:
        if len(df.columns) > idx:
            monto_raw = df.iloc[:, idx]
            # Check if it's a string with dots as thousands separator
            if monto_raw.dtype == 'object':
                # Convert "13.516.067" to 13516067
                monto_clean = monto_raw.astype(str).str.replace('.', '', regex=False)
                monto_numeric = pd.to_numeric(monto_clean, errors='coerce')
                if monto_numeric.notna().any():
                    monto_col = monto_numeric
                    break
            else:
                monto_col = pd.to_numeric(monto_raw, errors='coerce')
                break
    
    if monto_col is not None:
        df_transformed['MONTO_NUMERICO'] = monto_col
    else:
        df_transformed['MONTO_NUMERICO'] = None
    
    # Mark as completed if has amount
    if 'MONTO_NUMERICO' in df_transformed.columns:
        df_transformed['COMPLETADO'] = df_transformed['MONTO_NUMERICO'].notna() & (df_transformed['MONTO_NUMERICO'] > 0)
    else:
        df_transformed['COMPLETADO'] = False
    
    # Add source tracking
    df_transformed['FUENTE'] = source_file
    df_transformed['GRUPO_FUENTE'] = 'cgr'
    
    print(f"  Transformado: {len(df_transformed)} registros")
    print(f"  Columnas: {list(df_transformed.columns)}")
    
    return df_transformed


def transform_data(df: pd.DataFrame, source_file: str, source_group: str = 'otros') -> pd.DataFrame:
    """Transform data with business rules.
    
    Args:
        df: Input DataFrame.
        source_file: Source filename.
        source_group: Source group (inec, cgr, etc.)
    
    Returns:
        Transformed DataFrame.
    """
    df_transformed = df.copy()
    
    text_columns = ['OBJETO_CONTRACTUAL', 'ENCARGADO_PROVEDURIA', 'PROVEEDOR_ADJU']
    for col in text_columns:
        if col in df_transformed.columns:
            df_transformed[col] = df_transformed[col].apply(clean_text)
    
    monto_column = None
    for col in ['MONTO_ADJUDICADO_CRC', 'MONTO_ADJUDICADO', 'PRESUPUESTO_ESTIMADO', 'MONTO']:
        if col in df_transformed.columns:
            monto_column = col
            break
    
    if monto_column:
        df_transformed['MONTO_NUMERICO'] = df_transformed[monto_column].apply(parse_monto)
    else:
        df_transformed['MONTO_NUMERICO'] = None
    
    for col in ['NUMERO_PROCEDIMIENTO', 'NUMERO']:
        if col in df_transformed.columns:
            df_transformed['AÑO'] = df_transformed[col].apply(extract_year_from_procedure)
            break
    
    if 'COD_BIEN_SERVICIO' in df_transformed.columns:
        df_transformed['CATEGORIA_PRODUCTO'] = df_transformed['COD_BIEN_SERVICIO'].apply(categorize_product)
    
    tipo_col = None
    for col in ['TIPO_PROCEDIMIENTO', 'TIPO DE PROCEDIMIENTO']:
        if col in df_transformed.columns:
            tipo_col = col
            break
    
    if tipo_col:
        df_transformed['TIPO_PROCEDIMIENTO'] = df_transformed[tipo_col].apply(categorize_procedure_type)
    
    if 'PROVEEDOR_ADJU' in df_transformed.columns and monto_column:
        df_transformed['COMPLETADO'] = (
            df_transformed['PROVEEDOR_ADJU'].notna() & 
            df_transformed['MONTO_NUMERICO'].notna()
        )
    else:
        df_transformed['COMPLETADO'] = False
    
    df_transformed['FUENTE'] = source_file
    df_transformed['GRUPO_FUENTE'] = source_group
    
    return df_transformed


def create_schema(conn: sqlite3.Connection) -> None:
    """Create star schema in SQLite.
    
    Args:
        conn: Database connection.
    """
    print("\n" + "=" * 60)
    print("FASE 3: CREACIÓN DEL ESQUEMA")
    print("=" * 60)
    
    cursor = conn.cursor()
    
    tables = ['fact_compras', 'dim_encargado', 'dim_proveedor', 
              'dim_producto', 'dim_procedimiento', 'dim_tiempo']
    for table in tables:
        cursor.execute(f"DROP TABLE IF EXISTS {table}")
    conn.commit()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dim_tiempo (
            tiempo_id INTEGER PRIMARY KEY AUTOINCREMENT,
            año INTEGER NOT NULL,
            mes INTEGER,
            trimestre INTEGER,
            período TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dim_procedimiento (
            procedimiento_id INTEGER PRIMARY KEY AUTOINCREMENT,
            numero_procedimiento TEXT,
            tipo_procedimiento TEXT,
            objeto_contractual TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dim_producto (
            producto_id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo_bien_servicio REAL,
            categoria_producto TEXT,
            linea INTEGER
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dim_proveedor (
            proveedor_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_proveedor TEXT,
            tipo_entidad TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dim_encargado (
            encargado_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_encargado TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dim_fuente (
            fuente_id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_fuente TEXT UNIQUE,
            grupo_fuente TEXT
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS fact_compras (
            hecho_id INTEGER PRIMARY KEY AUTOINCREMENT,
            tiempo_id INTEGER,
            procedimiento_id INTEGER,
            producto_id INTEGER,
            proveedor_id INTEGER,
            encargado_id INTEGER,
            fuente_id INTEGER,
            monto_adjudicado REAL,
            numero_contrato TEXT,
            completado INTEGER,
            FOREIGN KEY (tiempo_id) REFERENCES dim_tiempo(tiempo_id),
            FOREIGN KEY (procedimiento_id) REFERENCES dim_procedimiento(procedimiento_id),
            FOREIGN KEY (producto_id) REFERENCES dim_producto(producto_id),
            FOREIGN KEY (proveedor_id) REFERENCES dim_proveedor(proveedor_id),
            FOREIGN KEY (encargado_id) REFERENCES dim_encargado(encargado_id),
            FOREIGN KEY (fuente_id) REFERENCES dim_fuente(fuente_id)
        )
    ''')
    
    conn.commit()
    print("Esquema de estrella creado exitosamente")


def load_data(conn: sqlite3.Connection, df: pd.DataFrame, source_file: str, source_group: str = 'otros') -> None:
    """Load transformed data into warehouse.
    
    Args:
        conn: Database connection.
        df: Transformed DataFrame.
        source_file: Source filename.
        source_group: Source group (inec, cgr, etc.)
    """
    cursor = conn.cursor()
    
    # Insert or update fuente with group
    cursor.execute(
        "INSERT OR IGNORE INTO dim_fuente (nombre_fuente, grupo_fuente) VALUES (?, ?)",
        (source_file, source_group)
    )
    cursor.execute(
        "UPDATE dim_fuente SET grupo_fuente = ? WHERE nombre_fuente = ?",
        (source_group, source_file)
    )
    cursor.execute("SELECT fuente_id FROM dim_fuente WHERE nombre_fuente = ?", (source_file,))
    fuente_id = cursor.fetchone()[0]
    
    # Check if this file has the required columns for procurement data
    if 'AÑO' not in df.columns:
        print(f"  ADVERTENCIA: {source_file} no tiene columna AÑO, omitiendo carga de hechos")
        conn.commit()
        return
    
    años_unicos = df['AÑO'].dropna().unique()
    for año in años_unicos:
        try:
            trimestre = (int(año) % 4) + 1
            cursor.execute(
                "INSERT OR IGNORE INTO dim_tiempo (año, trimestre) VALUES (?, ?)",
                (int(año), trimestre)
            )
        except (ValueError, TypeError):
            pass
    
    proc_cols = [c for c in df.columns if c in ['NUMERO_PROCEDIMIENTO', 'NUMERO']]
    if proc_cols:
        proc_col = proc_cols[0]
        cols_to_use = [proc_col]
        if 'OBJETO_CONTRACTUAL' in df.columns:
            cols_to_use.append('OBJETO_CONTRACTUAL')
        if 'TIPO_PROCEDIMIENTO' in df.columns:
            cols_to_use.append('TIPO_PROCEDIMIENTO')
        
        if cols_to_use:
            proc_df = df[cols_to_use].drop_duplicates()
            for _, row in proc_df.iterrows():
                try:
                    tipo_proc = row.get('TIPO_PROCEDIMIENTO') if 'TIPO_PROCEDIMIENTO' in df.columns else None
                    objeto = row.get('OBJETO_CONTRACTUAL') if 'OBJETO_CONTRACTUAL' in df.columns else None
                    cursor.execute(
                        "INSERT OR IGNORE INTO dim_procedimiento (numero_procedimiento, tipo_procedimiento, objeto_contractual) VALUES (?, ?, ?)",
                        (str(row[proc_col]), tipo_proc, objeto)
                    )
                except Exception:
                    pass
    
    if 'COD_BIEN_SERVICIO' in df.columns:
        cols_to_use = ['COD_BIEN_SERVICIO', 'CATEGORIA_PRODUCTO']
        if 'LINEA' in df.columns:
            cols_to_use.append('LINEA')
        prod_df = df[cols_to_use].drop_duplicates()
        for _, row in prod_df.iterrows():
            try:
                linea = row.get('LINEA') if 'LINEA' in df.columns else None
                cursor.execute(
                    "INSERT OR IGNORE INTO dim_producto (codigo_bien_servicio, categoria_producto, linea) VALUES (?, ?, ?)",
                    (row.get('COD_BIEN_SERVICIO'), row.get('CATEGORIA_PRODUCTO'), linea)
                )
            except Exception:
                pass
    
    if 'PROVEEDOR_ADJU' in df.columns:
        prov_df = df[['PROVEEDOR_ADJU']].drop_duplicates()
        for _, row in prov_df.iterrows():
            nombre = row['PROVEEDOR_ADJU']
            if pd.notna(nombre):
                tipo = 'Sociedad Anónima' if 'SOCIEDAD ANONIMA' in str(nombre).upper() else 'Otro'
                try:
                    cursor.execute(
                        "INSERT OR IGNORE INTO dim_proveedor (nombre_proveedor, tipo_entidad) VALUES (?, ?)",
                        (nombre, tipo)
                    )
                except Exception:
                    pass
    
    if 'ENCARGADO_PROVEDURIA' in df.columns:
        enc_df = df[['ENCARGADO_PROVEDURIA']].drop_duplicates()
        for _, row in enc_df.iterrows():
            nombre = row['ENCARGADO_PROVEDURIA']
            if pd.notna(nombre):
                try:
                    cursor.execute(
                        "INSERT OR IGNORE INTO dim_encargado (nombre_encargado) VALUES (?)",
                        (nombre,)
                    )
                except Exception:
                    pass
    
    conn.commit()
    
    print(f"  Cargando {len(df)} registros de {source_file}...")
    
    proc_cols = [c for c in df.columns if c in ['NUMERO_PROCEDIMIENTO', 'NUMERO']]
    prov_col = 'PROVEEDOR_ADJU'
    enc_col = 'ENCARGADO_PROVEDURIA'
    prod_col = 'COD_BIEN_SERVICIO'
    
    for _, row in df.iterrows():
        año = row.get('AÑO')
        tiempo_id = None
        if pd.notna(año):
            try:
                cursor.execute("SELECT tiempo_id FROM dim_tiempo WHERE año = ? LIMIT 1", (int(año),))
                result = cursor.fetchone()
                tiempo_id = result[0] if result else None
            except Exception:
                pass
        
        proc_num = row.get(proc_cols[0]) if proc_cols else None
        proc_id = None
        if proc_num:
            try:
                cursor.execute(
                    "SELECT procedimiento_id FROM dim_procedimiento WHERE numero_procedimiento = ? LIMIT 1",
                    (str(proc_num),)
                )
                result = cursor.fetchone()
                proc_id = result[0] if result else None
            except Exception:
                pass
        
        prod_code = row.get(prod_col)
        prod_id = None
        if pd.notna(prod_code):
            try:
                cursor.execute(
                    "SELECT producto_id FROM dim_producto WHERE codigo_bien_servicio = ? LIMIT 1",
                    (prod_code,)
                )
                result = cursor.fetchone()
                prod_id = result[0] if result else None
            except Exception:
                pass
        
        prov_name = row.get(prov_col)
        prov_id = None
        if pd.notna(prov_name):
            try:
                cursor.execute(
                    "SELECT proveedor_id FROM dim_proveedor WHERE nombre_proveedor = ? LIMIT 1",
                    (prov_name,)
                )
                result = cursor.fetchone()
                prov_id = result[0] if result else None
            except Exception:
                pass
        
        enc_name = row.get(enc_col)
        enc_id = None
        if pd.notna(enc_name):
            try:
                cursor.execute(
                    "SELECT encargado_id FROM dim_encargado WHERE nombre_encargado = ? LIMIT 1",
                    (enc_name,)
                )
                result = cursor.fetchone()
                enc_id = result[0] if result else None
            except Exception:
                pass
        
        try:
            cursor.execute('''
                INSERT INTO fact_compras 
                (tiempo_id, procedimiento_id, producto_id, proveedor_id, encargado_id, fuente_id,
                 monto_adjudicado, numero_contrato, completado)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                tiempo_id, proc_id, prod_id, prov_id, enc_id, fuente_id,
                row.get('MONTO_NUMERICO'), row.get('NUMERO_CONTRATO'),
                1 if row.get('COMPLETADO', False) else 0
            ))
        except Exception:
            pass
    
    conn.commit()


def run_etl():
    """Execute complete ETL process for all datasets."""
    print("\n" + "=" * 60)
    print("INSIGHTCR - PROCESO ETL (Multi-Dataset)")
    print("Plataforma de Análisis de Datos Abiertos del INEC Costa Rica")
    print("=" * 60 + "\n")
    
    os.makedirs(DATA_DIR, exist_ok=True)
    
    conn = sqlite3.connect(str(DB_PATH))
    
    try:
        csv_files = discover_csv_files()
        
        if not csv_files:
            print("No se encontraron archivos CSV en data/raw/")
            return
        
        create_schema(conn)
        
        total_records = 0
        for csv_info in csv_files:
            csv_file = csv_info['path']
            source_group = csv_info['source_group']
            print(f"\nProcesando: [{source_group}] {csv_file.name}")
            
            df = extract_data(csv_file)
            
            if df.empty:
                print(f"  Saltando archivo vacío o con errores")
                continue
            
            # Use source-specific transformation
            if source_group == 'cgr':
                df_transformed = transform_cgr_data(df, csv_file.name)
            else:
                df_transformed = transform_data(df, csv_file.name, source_group)
            
            load_data(conn, df_transformed, csv_file.name, source_group)
            
            total_records += len(df_transformed)
        
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM fact_compras")
        total_hechos = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dim_tiempo")
        total_tiempo = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dim_procedimiento")
        total_proc = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dim_producto")
        total_prod = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dim_proveedor")
        total_prov = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dim_encargado")
        total_enc = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dim_fuente")
        total_fuentes = cursor.fetchone()[0]
        
        print("\n" + "=" * 60)
        print("ESTADÍSTICAS DEL WAREHOUSE")
        print("=" * 60)
        print(f"  Total archivos procesados: {len(csv_files)}")
        print(f"  Total registros cargados: {total_hechos}")
        print(f"  Dimensión Tiempo (años): {total_tiempo}")
        print(f"  Dimensión Procedimiento: {total_proc}")
        print(f"  Dimensión Producto: {total_prod}")
        print(f"  Dimensión Proveedor: {total_prov}")
        print(f"  Dimensión Encargado: {total_enc}")
        print(f"  Dimensión Fuente: {total_fuentes}")
        
        print("\n" + "=" * 60)
        print("PROCESO ETL COMPLETADO EXITOSAMENTE")
        print("=" * 60)
        
    except Exception as e:
        print(f"\nERROR durante el proceso ETL: {e}")
        raise
    finally:
        conn.close()


def get_connection() -> sqlite3.Connection:
    """Get database connection.
    
    Returns:
        SQLite connection.
    """
    return sqlite3.connect(str(DB_PATH))


if __name__ == "__main__":
    run_etl()
