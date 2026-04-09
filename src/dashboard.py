#!/usr/bin/env python3
"""
InsightCR - Dashboard
Plataforma de Análisis de Datos Abiertos para el INEC Costa Rica
Ejecutar con: streamlit run dashboard.py
"""

import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os
import locale

# Set Spanish locale for number formatting
try:
    locale.setlocale(locale.LC_ALL, 'es_CR.UTF-8')
except locale.Error:
    try:
        locale.setlocale(locale.LC_ALL, 'Spanish_Spain.1252')
    except locale.Error:
        pass  # Fallback to default if locale not available


def format_number_es(value):
    """Format number in Spanish style with space as thousand separator and comma for decimals (ISO/RAE)."""
    if value is None or pd.isna(value):
        return "N/A"
    try:
        # Use space for thousands separator, comma for decimals
        return f"{int(value):,}".replace(",", " ")
    except (ValueError, TypeError):
        return str(value)


def format_currency_es(value):
    """Format currency in Costa Rica colones format (ISO/RAE: space thousands, comma decimals)."""
    if value is None or pd.isna(value):
        return "N/A"
    try:
        return f"₡{int(value):,}".replace(",", " ")
    except (ValueError, TypeError):
        return str(value)


def format_millions_es(value):
    """Format number as millions in Spanish (ISO/RAE: space thousands, comma decimals)."""
    if value is None or pd.isna(value):
        return "N/A"
    try:
        millions = value / 1e6
        # Format with comma as thousands separator first, then replace properly
        formatted = f"{millions:,.1f}"
        # Replace thousands separator (comma) with space, keep decimal (period) as comma
        formatted = formatted.replace(",", "X").replace(".", ",").replace("X", " ")
        return f"₡{formatted}"
    except (ValueError, TypeError):
        return str(value)


def format_billions_es(value):
    """Format number as thousands of millions (billones) in Spanish.
    
    In Spanish:
    - Millón = 1,000,000 (1 million)
    - Mil millones / Millardo = 1,000,000,000 (1 thousand millions / billion)
    - Billón = 1,000,000,000,000 (1 million millions - trillion in English)
    """
    if value is None or pd.isna(value):
        return "N/A"
    try:
        billions = value / 1e9  # Thousands of millions (mil millones)
        formatted = f"{billions:,.2f}"
        # Replace: comma thousands -> space, period -> comma
        formatted = formatted.replace(",", "X").replace(".", ",").replace("X", " ")
        return f"₡{formatted}"
    except (ValueError, TypeError):
        return str(value)


def number_to_text_es(value, precision=0):
    """Convert number to Spanish text representation.
    
    Args:
        value: Number to convert
        precision: Decimal precision
        
    Returns:
        String with number in Spanish (e.g., "1.23 mil millones")
    """
    if value is None or pd.isna(value):
        return "N/A"
    try:
        abs_value = abs(value)
        sign = "-" if value < 0 else ""
        
        if abs_value >= 1e12:
            return f"{sign}{abs_value/1e12:,.1f} billions"
        elif abs_value >= 1e9:
            return f"{sign}{abs_value/1e9:,.1f} mil millones"
        elif abs_value >= 1e6:
            return f"{sign}{abs_value/1e6:,.1f} millones"
        elif abs_value >= 1e3:
            return f"{sign}{abs_value/1e3:,.1f} mil"
        else:
            return f"{sign}{abs_value:,.0f}"
    except (ValueError, TypeError):
        return str(value)

# Configuration
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'insightcr.db')

# Initialize session state for source filter
if 'selected_source' not in st.session_state:
    st.session_state.selected_source = 'Todos'

# Page config
st.set_page_config(
    page_title="InsightCR - Análisis de Compras INEC",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .main {
        background-color: #f5f5f5;
    }
    .stApp {
        background-color: #ffffff;
    }
    .title {
        font-size: 36px;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        padding: 20px;
    }
    .subtitle {
        font-size: 18px;
        color: #666;
        text-align: center;
        margin-bottom: 30px;
    }
    .metric-card {
        background-color: #e8f4f8;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
    }
    .kpi-value {
        font-size: 32px;
        font-weight: bold;
        color: #1f77b4;
    }
    .kpi-label {
        font-size: 14px;
        color: #666;
    }
    </style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=60)
def get_available_source_groups():
    """Get list of available source groups (INEC, CGR, etc.) that have actual records.
    
    Returns:
        List of source groups.
    """
    if not os.path.exists(DB_PATH):
        return ['Todos']
    
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query("""
            SELECT DISTINCT f.grupo_fuente
            FROM dim_fuente f
            LEFT JOIN fact_compras fc ON f.fuente_id = fc.fuente_id
            WHERE f.grupo_fuente IS NOT NULL 
              AND fc.hecho_id IS NOT NULL
            ORDER BY f.grupo_fuente
        """, conn)
        
        groups = df['grupo_fuente'].tolist() if not df.empty else []
        return ['Todos'] + groups
    except Exception as e:
        print(f"Error getting source groups: {e}")
        return ['Todos']
    finally:
        conn.close()


@st.cache_data(ttl=60)
def get_available_sources():
    """Get list of available data sources that have actual records.
    
    Only returns sources with data in fact_compras to avoid showing
    empty options in the dropdown.
    """
    if not os.path.exists(DB_PATH):
        return ['Todos']
    
    conn = sqlite3.connect(DB_PATH)
    try:
        # Only get sources that have actual records
        df = pd.read_sql_query("""
            SELECT f.nombre_fuente, f.grupo_fuente, COUNT(fc.hecho_id) as num_registros
            FROM dim_fuente f
            LEFT JOIN fact_compras fc ON f.fuente_id = fc.fuente_id
            GROUP BY f.nombre_fuente
            HAVING COUNT(fc.hecho_id) > 0
            ORDER BY f.grupo_fuente, num_registros DESC, f.nombre_fuente
        """, conn)
        
        # Format with record count for better UX
        sources = df['nombre_fuente'].tolist()
        return ['Todos'] + sources
    except Exception as e:
        print(f"Error getting sources: {e}")
        return ['Todos']
    finally:
        conn.close()


@st.cache_data(ttl=60)
def get_sources_for_group(grupo_fuente: str):
    """Get list of sources for a specific group.
    
    Args:
        grupo_fuente: Source group name.
    
    Returns:
        List of source names in that group.
    """
    if not os.path.exists(DB_PATH):
        return []
    
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query("""
            SELECT f.nombre_fuente
            FROM dim_fuente f
            LEFT JOIN fact_compras fc ON f.fuente_id = fc.fuente_id
            WHERE f.grupo_fuente = ? AND fc.hecho_id IS NOT NULL
            GROUP BY f.nombre_fuente
            ORDER BY f.nombre_fuente
        """, conn, params=(grupo_fuente,))
        
        return df['nombre_fuente'].tolist() if not df.empty else []
    except Exception as e:
        print(f"Error getting sources for group: {e}")
        return []
    finally:
        conn.close()


@st.cache_data(ttl=60)
def get_source_data_profile(selected_source='Todos'):
    """Analyze what data dimensions are available for the selected source.
    
    Returns a dict with available data dimensions and their counts.
    """
    if not os.path.exists(DB_PATH):
        return {}
    
    conn = sqlite3.connect(DB_PATH)
    
    try:
        # Build query based on source
        fuente_where = ""
        fuente_params = ()
        if selected_source != 'Todos':
            fuente_where = " WHERE f.nombre_fuente = ?"
            fuente_params = (selected_source,)
        
        fuente_join = ""
        if selected_source != 'Todos':
            fuente_join = " JOIN dim_fuente f ON fc.fuente_id = f.fuente_id"
        
        # Get counts for each dimension
        query = f"""
            SELECT 
                COUNT(*) as total_registros,
                SUM(CASE WHEN fc.monto_adjudicado IS NOT NULL AND fc.monto_adjudicado > 0 THEN 1 ELSE 0 END) as tiene_monto,
                COUNT(DISTINCT CASE WHEN t.año IS NOT NULL THEN t.año END) as tiene_años,
                COUNT(DISTINCT CASE WHEN t.mes IS NOT NULL AND t.mes > 0 THEN 1 END) as tiene_meses,
                COUNT(DISTINCT CASE WHEN pr.tipo_procedimiento IS NOT NULL THEN pr.procedimiento_id END) as tiene_procedimientos,
                COUNT(DISTINCT CASE WHEN pr.objeto_contractual IS NOT NULL THEN pr.procedimiento_id END) as tiene_objeto,
                COUNT(DISTINCT CASE WHEN p.categoria_producto IS NOT NULL THEN p.producto_id END) as tiene_categorias,
                COUNT(DISTINCT CASE WHEN pv.nombre_proveedor IS NOT NULL THEN pv.proveedor_id END) as tiene_proveedores,
                COUNT(DISTINCT CASE WHEN e.nombre_encargado IS NOT NULL THEN e.encargado_id END) as tiene_encargados,
                COUNT(DISTINCT CASE WHEN fc.numero_contrato IS NOT NULL THEN 1 END) as tiene_contratos
            FROM fact_compras fc
            LEFT JOIN dim_tiempo t ON fc.tiempo_id = t.tiempo_id
            LEFT JOIN dim_procedimiento pr ON fc.procedimiento_id = pr.procedimiento_id
            LEFT JOIN dim_producto p ON fc.producto_id = p.producto_id
            LEFT JOIN dim_proveedor pv ON fc.proveedor_id = pv.proveedor_id
            LEFT JOIN dim_encargado e ON fc.encargado_id = e.encargado_id
            {fuente_join}
            {fuente_where}
        """
        
        df = pd.read_sql_query(query, conn, params=fuente_params)
        
        if df.empty:
            return {}
        
        row = df.iloc[0]
        
        profile = {
            'total_registros': row['total_registros'],
            'has_monto': row['tiene_monto'] > 0,
            'has_años': row['tiene_años'] > 0,
            'has_meses': row['tiene_meses'] > 0,
            'has_procedimientos': row['tiene_procedimientos'] > 0,
            'has_objeto': row['tiene_objeto'] > 0,
            'has_categorias': row['tiene_categorias'] > 0,
            'has_proveedores': row['tiene_proveedores'] > 0,
            'has_encargados': row['tiene_encargados'] > 0,
            'has_contratos': row['tiene_contratos'] > 0,
            'num_años': row['tiene_años'],
            'num_proveedores': row['tiene_proveedores'],
            'num_categorias': row['tiene_categorias'],
        }
        
        return profile
        
    except Exception as e:
        print(f"Error getting source profile: {e}")
        return {}
    finally:
        conn.close()


def get_available_views(profile):
    """Determine which views to show based on available data.
    
    Args:
        profile: Data profile from get_source_data_profile()
    
    Returns:
        List of view names that can be displayed
    """
    views = []
    
    if profile.get('total_registros', 0) == 0:
        return views
    
    # Always available: Overview/Dashboard
    views.append('overview')
    
    # Temporal views
    if profile.get('has_años', False):
        views.append('evolucion_anual')
    if profile.get('has_meses', False):
        views.append('evolucion_mensual')
    
    # Categorical views
    if profile.get('has_procedimientos', False):
        views.append('procedimientos')
    if profile.get('has_categorias', False):
        views.append('categorias')
    if profile.get('has_proveedores', False):
        views.append('proveedores')
    if profile.get('has_encargados', False):
        views.append('encargados')
    
    # Data details
    views.append('datos')
    
    return views


def get_view_title(view_name, profile):
    """Get user-friendly title for view based on available data."""
    titles = {
        'overview': '📊 Resumen General',
        'evolucion_anual': '📈 Evolución por Año',
        'evolucion_mensual': '📅 Tendencia Mensual',
        'procedimientos': '📋 Tipos de Procedimiento',
        'categorias': '🏷️ Categorías de Producto',
        'proveedores': '🤝 Proveedores',
        'encargados': '👤 Encargados',
        'datos': '📋 Datos Detallados'
    }
    return titles.get(view_name, view_name)


@st.cache_data(ttl=60)  # Cache for 60 seconds to allow data refresh
def load_data(selected_source='Todos'):
    """Carga datos desde el warehouse SQLite.
    
    Args:
        selected_source: Filter by source file, 'Todos' for all.
    """
    if not os.path.exists(DB_PATH):
        st.error("Base de datos no encontrada. Ejecute primero el proceso ETL.")
        return None
    
    conn = sqlite3.connect(DB_PATH)
    
    # Build WHERE clause for source filtering
    fuente_where = ""
    fuente_params = ()
    if selected_source != 'Todos':
        fuente_where = " AND f.nombre_fuente = ?"
        fuente_params = (selected_source,)
    
    fuente_join = ""
    if selected_source != 'Todos':
        fuente_join = " JOIN dim_fuente f ON fc.fuente_id = f.fuente_id"
    
    # Consulta para métricas generales
    query_hechos = f"""
        SELECT 
            COUNT(*) as total_registros,
            SUM(monto_adjudicado) as monto_total,
            SUM(CASE WHEN completado = 1 THEN 1 ELSE 0 END) as completados
        FROM fact_compras fc
        {fuente_join}
        WHERE 1=1{fuente_where}
    """
    df_hechos = pd.read_sql_query(query_hechos, conn, params=fuente_params)
    
    # Consulta para conteo único de proveedores
    query_proveedores_count = f"""
        SELECT COUNT(DISTINCT proveedor_id) as total_proveedores
        FROM fact_compras fc
        {fuente_join}
        WHERE proveedor_id IS NOT NULL{fuente_where}
    """
    df_prov_count = pd.read_sql_query(query_proveedores_count, conn, params=fuente_params)
    
    # Consulta para evolución por año
    query_año = f"""
        SELECT 
            t.año,
            COUNT(*) as num_compras,
            SUM(fc.monto_adjudicado) as monto
        FROM fact_compras fc
        JOIN dim_tiempo t ON fc.tiempo_id = t.tiempo_id
        {fuente_join}
        WHERE 1=1{fuente_where}
        GROUP BY t.año
        ORDER BY t.año
    """
    df_año = pd.read_sql_query(query_año, conn, params=fuente_params)
    
    # Consulta por categoría
    query_categoria = f"""
        SELECT 
            p.categoria_producto,
            COUNT(*) as num_compras,
            SUM(fc.monto_adjudicado) as monto
        FROM fact_compras fc
        JOIN dim_producto p ON fc.producto_id = p.producto_id
        {fuente_join}
        WHERE 1=1{fuente_where}
        GROUP BY p.categoria_producto
        ORDER BY monto DESC
    """
    df_categoria = pd.read_sql_query(query_categoria, conn, params=fuente_params)
    
    # Consulta top proveedores
    query_proveedores = f"""
        SELECT 
            pr.nombre_proveedor,
            COUNT(*) as num_contratos,
            SUM(fc.monto_adjudicado) as monto_total
        FROM fact_compras fc
        JOIN dim_proveedor pr ON fc.proveedor_id = pr.proveedor_id
        {fuente_join}
        WHERE pr.nombre_proveedor IS NOT NULL{fuente_where}
        GROUP BY pr.nombre_proveedor
        ORDER BY monto_total DESC
        LIMIT 15
    """
    df_proveedores = pd.read_sql_query(query_proveedores, conn, params=fuente_params)
    
    # Consulta por tipo de procedimiento
    query_tipo = f"""
        SELECT 
            pr.tipo_procedimiento,
            COUNT(*) as num_compras,
            SUM(fc.monto_adjudicado) as monto
        FROM fact_compras fc
        JOIN dim_procedimiento pr ON fc.procedimiento_id = pr.procedimiento_id
        {fuente_join}
        WHERE pr.tipo_procedimiento IS NOT NULL{fuente_where}
        GROUP BY pr.tipo_procedimiento
    """
    df_tipo = pd.read_sql_query(query_tipo, conn, params=fuente_params)
    
    # Consulta encargados
    query_encargados = f"""
        SELECT 
            e.nombre_encargado,
            COUNT(*) as num_procedimientos,
            SUM(fc.monto_adjudicado) as monto_total
        FROM fact_compras fc
        JOIN dim_encargado e ON fc.encargado_id = e.encargado_id
        {fuente_join}
        WHERE e.nombre_encargado IS NOT NULL{fuente_where}
        GROUP BY e.nombre_encargado
        ORDER BY monto_total DESC
    """
    df_encargados = pd.read_sql_query(query_encargados, conn, params=fuente_params)
    
    # Consulta datos mensuales
    query_mensual = f"""
        SELECT 
            t.año,
            t.mes,
            SUM(fc.monto_adjudicado) as monto
        FROM fact_compras fc
        JOIN dim_tiempo t ON fc.tiempo_id = t.tiempo_id
        {fuente_join}
        WHERE t.año IS NOT NULL{fuente_where}
        GROUP BY t.año, t.mes
        ORDER BY t.año, t.mes
    """
    df_mensual = pd.read_sql_query(query_mensual, conn, params=fuente_params)
    
    conn.close()
    
    return {
        'hechos': df_hechos,
        'año': df_año,
        'categoria': df_categoria,
        'proveedores': df_proveedores,
        'tipo': df_tipo,
        'encargados': df_encargados,
        'mensual': df_mensual,
        'proveedores_count': df_prov_count,
        'selected_source': selected_source
    }

def show_kpis(data):
    """Muestra los indicadores clave de rendimiento"""
    st.markdown("### 📊 Indicadores Clave de Gestión")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total = data['hechos'].iloc[0]['total_registros'] or 0
        total_formatted = format_number_es(total)
        st.markdown(f"""
            <div class="metric-card" title="Total de registros de compras en la base de datos">
                <div class="kpi-value" title="Total de registros">{total_formatted}</div>
                <div class="kpi-label">Total Registros</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col2:
        monto = data['hechos'].iloc[0]['monto_total'] or 0
        monto_formatted = format_millions_es(monto)
        display_label = "Monto Total (Millones CRC)"
        tooltip_text = ""
        
        # Determine if we should show as mil millones (over 1000 millones)
        if monto >= 1e9:  # Over 1000 million (mil millones)
            display_label = "Monto Total (Mil Millones CRC)"
            monto_billions = format_billions_es(monto)
            monto_formatted = monto_billions
        
        # Create detailed tooltip with both millions and full amount
        monto_full = format_currency_es(monto)
        monto_text = number_to_text_es(monto)
        tooltip_text = f"Monto total: {monto_full} ({monto_text} colones)"
        
        st.markdown(f"""
            <div class="metric-card" title="{tooltip_text}">
                <div class="kpi-value" title="{tooltip_text}">{monto_formatted}</div>
                <div class="kpi-label" title="{tooltip_text}">{display_label}</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col3:
        completados = data['hechos'].iloc[0]['completados'] or 0
        # Fix: Show "N/A" if the source doesn't track completion status
        if total > 0 and completados > 0:
            pct = (completados / total * 100)
            pct_text = f"{pct:.1f}%"
            pct_title = f"Registros completados: {format_number_es(completados)} de {format_number_es(total)}"
        else:
            pct_text = "N/A"
            pct_title = "Esta fuente no tiene datos de completado"
        st.markdown(f"""
            <div class="metric-card" title="{pct_title}">
                <div class="kpi-value" title="{pct_title}">{pct_text}</div>
                <div class="kpi-label">Tasa de Completación</div>
            </div>
        """, unsafe_allow_html=True)
    
    with col4:
        # Use actual unique provider count from database
        proveedores = data['proveedores_count'].iloc[0]['total_proveedores'] if 'proveedores_count' in data else len(data['proveedores'])
        proveedores_formatted = format_number_es(proveedores)
        st.markdown(f"""
            <div class="metric-card" title="Cantidad total de proveedores únicos en los datos">
                <div class="kpi-value" title="Proveedores únicos">{proveedores_formatted}</div>
                <div class="kpi-label">Proveedores Únicos</div>
            </div>
        """, unsafe_allow_html=True)

def show_evolution_chart(data):
    """Muestra gráfico de evolución temporal"""
    st.markdown("### 📈 Evolución Temporal de Compras")
    
    df = data['año'].dropna().copy()
    
    if df.empty:
        st.warning("No hay datos disponibles para mostrar")
        return
    
    # Ensure year is integer for display
    df['año'] = df['año'].astype(int)
    
    # Add formatted columns for tooltips
    df['num_compras_formatted'] = df['num_compras'].apply(format_number_es)
    df['monto_formatted'] = df['monto'].apply(format_currency_es)
    
    # Crear gráfico de barras y línea
    fig = make_subplots(specs=[[{"secondary_y": True}]])
    
    fig.add_trace(
        go.Bar(
            x=df['año'],
            y=df['num_compras'],
            name="Número de Compras",
            marker_color='#1f77b4',
            opacity=0.7,
            hovertemplate=(
                "<b>Año: %{x}</b><br>"
                "Número de Compras: %{customdata[0]}<br>"
                "Monto: %{customdata[1]}<br>"
                "<extra></extra>"
            ),
            customdata=df[['num_compras_formatted', 'monto_formatted']].values
        ),
        secondary_y=False
    )
    
    fig.add_trace(
        go.Scatter(
            x=df['año'],
            y=df['monto'],
            name="Monto (CRC)",
            line=dict(color='#ff7f0e', width=3),
            mode='lines+markers',
            hovertemplate=(
                "<b>Año: %{x}</b><br>"
                "Monto: %{text}<br>"
                "<extra></extra>"
            ),
            text=df['monto_formatted']
        ),
        secondary_y=True
    )
    
    fig.update_layout(
        title_text="Compras Institucionales por Año",
        xaxis_title="Año",
        xaxis=dict(
            tickmode='linear',
            dtick=1,
            tickformat='d'
        ),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        height=400,
        hovermode="x unified"
    )
    
    # Format y-axis labels - use custom tick format for Spanish numbers
    fig.update_yaxes(title_text="Número de Compras", secondary_y=False, tickformat="d")
    # Use tickvals and ticktext for proper Spanish format
    max_monto = df['monto'].max()
    if max_monto >= 1e9:
        # Use "mil millones" format
        tickvals = [i * 1e9 for i in range(0, int(max_monto/1e9) + 2)]
        ticktext = [f'{v/1e9:.1f} mil M' for v in tickvals]
        fig.update_yaxes(title_text="Monto (CRC)", secondary_y=True, tickvals=tickvals, ticktext=ticktext)
    elif max_monto >= 1e6:
        tickvals = [i * 1e6 for i in range(0, int(max_monto/1e6) + 2)]
        ticktext = [f'{v/1e6:.0f} M' for v in tickvals]
        fig.update_yaxes(title_text="Monto (CRC)", secondary_y=True, tickvals=tickvals, ticktext=ticktext)
    else:
        fig.update_yaxes(title_text="Monto (CRC)", secondary_y=True, tickformat="₡,.0f")
    
    st.plotly_chart(fig, use_container_width=True)

def show_category_chart(data):
    """Muestra gráfico de categorías - with fallback for sources without category data"""
    st.markdown("### 🏷️ Distribución por Categoría de Producto")
    
    df = data['categoria'].dropna().copy()
    
    if df.empty:
        # Try to show tipo_procedimiento as alternative
        df_tipo = data.get('tipo_procedimiento', pd.DataFrame()).dropna()
        
        if not df_tipo.empty:
            st.info("ℹ️ Esta fuente no tiene datos de categorías de productos. Mostrando distribución por Tipo de Procedimiento en su lugar.")
            
            df_top = df_tipo.head(10).copy()
            df_top['monto_formatted'] = df_top['monto'].apply(format_currency_es)
            
            fig = px.bar(
                df_top,
                x='monto',
                y='tipo_procedimiento',
                orientation='h',
                title="Distribución por Tipo de Procedimiento",
                color='monto',
                color_continuous_scale='Greens',
                text='monto',
                custom_data=['monto_formatted']
            )
            
            fig.update_layout(
                height=500,
                xaxis_title="Monto (CRC)",
                yaxis_title="Tipo de Procedimiento",
                showlegend=False
            )
            
            fig.update_traces(
                texttemplate='%{customdata[0]}',
                textposition='outside',
                hovertemplate="<b>%{y}</b><br>Monto: %{customdata[0]}<br><extra></extra>"
            )
            
            # Format x-axis with Spanish number format
            max_monto_fallback = df_top['monto'].max()
            if max_monto_fallback >= 1e9:
                tickvals = [i * 1e9 for i in range(0, int(max_monto_fallback/1e9) + 2)]
                ticktext = [f'₡{v/1e9:.1f} mil M' for v in tickvals]
                fig.update_xaxes(tickvals=tickvals, ticktext=ticktext)
            elif max_monto_fallback >= 1e6:
                tickvals = [i * 1e6 for i in range(0, int(max_monto_fallback/1e6) + 2)]
                ticktext = [f'₡{v/1e6:.0f} M' for v in tickvals]
                fig.update_xaxes(tickvals=tickvals, ticktext=ticktext)
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No hay datos disponibles para esta visualización")
        return
    
    # Top 10 categorías
    df_top = df.head(10).copy()
    
    # Add formatted column for tooltips
    df_top['monto_formatted'] = df_top['monto'].apply(format_currency_es)
    df_top['num_formatted'] = df_top['num_compras'].apply(format_number_es)
    
    fig = px.bar(
        df_top,
        x='monto',
        y='categoria_producto',
        orientation='h',
        title="Top 10 Categorías por Monto",
        color='monto',
        color_continuous_scale='Blues',
        text='monto',
        custom_data=['monto_formatted', 'num_formatted']
    )
    
    fig.update_layout(
        height=500,
        xaxis_title="Monto (CRC)",
        yaxis_title="Categoría",
        showlegend=False
    )
    
    # Format x-axis (monto values) with Spanish number format for horizontal bar chart
    max_monto_cat = df_top['monto'].max()
    if max_monto_cat >= 1e9:
        tickvals = [i * 1e9 for i in range(0, int(max_monto_cat/1e9) + 2)]
        ticktext = [f'₡{v/1e9:.1f} mil M' for v in tickvals]
        fig.update_xaxes(tickvals=tickvals, ticktext=ticktext)
    elif max_monto_cat >= 1e6:
        tickvals = [i * 1e6 for i in range(0, int(max_monto_cat/1e6) + 2)]
        ticktext = [f'₡{v/1e6:.0f} M' for v in tickvals]
        fig.update_xaxes(tickvals=tickvals, ticktext=ticktext)
    
    fig.update_traces(
        texttemplate='%{customdata[0]}',
        textposition='outside',
        hovertemplate="<b>%{y}</b><br>Monto: %{customdata[0]}<br>Número de compras: %{customdata[1]}<br><extra></extra>"
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_providers_chart(data):
    """Muestra gráfico de proveedores - with fallback for sources without provider data"""
    st.markdown("### 🤝 Top 15 Proveedores por Monto")
    
    df = data['proveedores'].dropna().head(15).copy()
    
    if df.empty:
        # Try to show procedure data as alternative
        df_proc = data.get('procedimientos', pd.DataFrame()).dropna()
        
        if not df_proc.empty:
            st.info("ℹ️ Esta fuente no tiene datos de proveedores. Mostrando lista de procedimientos en su lugar.")
            
            df_top = df_proc.head(15).copy()
            df_top['monto_formatted'] = df_top['monto_total'].apply(format_currency_es)
            
            fig = px.bar(
                df_top,
                x='monto_total',
                y='nombre_procedimiento',
                orientation='h',
                title="Top 15 Procedimientos por Monto",
                color='monto_total',
                color_continuous_scale='Oranges',
                text='monto_total',
                custom_data=['monto_formatted']
            )
            
            fig.update_layout(
                height=500,
                xaxis_title="Monto (CRC)",
                yaxis_title="Procedimiento",
                showlegend=False
            )
            
            fig.update_traces(
                texttemplate='%{customdata[0]}',
                textposition='outside',
                hovertemplate="<b>%{y}</b><br>Monto: %{customdata[0]}<br><extra></extra>"
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No hay datos disponibles para esta visualización")
        return
    
    # Add formatted columns for tooltips
    df['monto_formatted'] = df['monto_total'].apply(format_currency_es)
    df['contratos_formatted'] = df['num_contratos'].apply(format_number_es)
    
    fig = px.treemap(
        df,
        path=['nombre_proveedor'],
        values='monto_total',
        title="Distribución de Compras por Proveedor",
        color='monto_total',
        color_continuous_scale='Greens',
        custom_data=['monto_formatted', 'contratos_formatted']
    )
    
    fig.update_layout(height=500)
    fig.update_traces(
        hovertemplate="<b>%{label}</b><br>Monto: %{customdata[0]}<br>Contratos: %{customdata[1]}<br><extra></extra>"
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_procedure_type_chart(data):
    """Muestra gráfico de tipos de procedimiento - with fallback for missing data"""
    st.markdown("### 📋 Distribución por Tipo de Procedimiento")
    
    df = data['tipo'].dropna().copy()
    
    if df.empty:
        # Try to show category data as alternative
        df_cat = data.get('categoria', pd.DataFrame()).dropna()
        
        if not df_cat.empty:
            st.info("ℹ️ Esta fuente no tiene datos de tipo de procedimiento. Mostrando distribución por Categoría en su lugar.")
            
            df_top = df_cat.head(10).copy()
            df_top['monto_formatted'] = df_top['monto'].apply(format_currency_es)
            
            fig = px.bar(
                df_top,
                x='monto',
                y='categoria_producto',
                orientation='h',
                title="Distribución por Categoría de Producto",
                color='monto',
                color_continuous_scale='Blues',
                text='monto',
                custom_data=['monto_formatted']
            )
            
            fig.update_layout(
                height=500,
                xaxis_title="Monto (CRC)",
                yaxis_title="Categoría",
                showlegend=False
            )
            
            fig.update_traces(
                texttemplate='%{customdata[0]}',
                textposition='outside',
                hovertemplate="<b>%{y}</b><br>Monto: %{customdata[0]}<br><extra></extra>"
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.warning("No hay datos disponibles para esta visualización")
        return
    
    # Add formatted columns for tooltips
    df['monto_formatted'] = df['monto'].apply(format_currency_es)
    df['num_formatted'] = df['num_compras'].apply(format_number_es)
    
    fig = make_subplots(rows=1, cols=2, specs=[[{'type':'pie'}, {'type':'bar'}]],
                       subplot_titles=('Por Número', 'Por Monto'))
    
    fig.add_trace(
        go.Pie(
            labels=df['tipo_procedimiento'],
            values=df['num_compras'],
            hole=0.4,
            textinfo='label+percent',
            hovertemplate="<b>%{label}</b><br>Compras: %{value}<br>%{percent}<br><extra></extra>"
        ),
        row=1, col=1
    )
    
    fig.add_trace(
        go.Bar(
            x=df['tipo_procedimiento'],
            y=df['monto'],
            marker_color='#2ca02c',
            customdata=df['monto_formatted'].values,
            hovertemplate="<b>%{x}</b><br>Monto: %{customdata}<br><extra></extra>"
        ),
        row=1, col=2
    )
    
    fig.update_layout(height=400, showlegend=False)
    fig.update_yaxes(title_text="Monto (CRC)", row=1, col=2)
    
    # Format y-axis for "Por Monto" chart with Spanish number format
    max_monto_tipo = df['monto'].max()
    if max_monto_tipo >= 1e9:
        tickvals = [i * 1e9 for i in range(0, int(max_monto_tipo/1e9) + 2)]
        ticktext = [f'₡{v/1e9:.1f} mil M' for v in tickvals]
        fig.update_yaxes(tickvals=tickvals, ticktext=ticktext, row=1, col=2)
    elif max_monto_tipo >= 1e6:
        tickvals = [i * 1e6 for i in range(0, int(max_monto_tipo/1e6) + 2)]
        ticktext = [f'₡{v/1e6:.0f} M' for v in tickvals]
        fig.update_yaxes(tickvals=tickvals, ticktext=ticktext, row=1, col=2)
    
    st.plotly_chart(fig, use_container_width=True)

def show_monthly_trend(data):
    """Muestra tendencia mensual"""
    st.markdown("### 📅 Tendencia Mensual de Gastos")
    
    df = data['mensual'].dropna().copy()
    
    if df.empty:
        st.warning("No hay datos disponibles")
        return
    
    # Ensure year and month are integers for display
    df['año'] = df['año'].astype(int)
    df['mes'] = df['mes'].astype(int)
    
    # Add formatted column for tooltips
    df['monto_formatted'] = df['monto'].apply(format_currency_es)
    
    # Create date
    df['fecha'] = pd.to_datetime(df['año'].astype(str) + '-' + df['mes'].astype(str).str.zfill(2) + '-01', errors='coerce')
    df = df.dropna(subset=['fecha'])
    df = df.sort_values('fecha')
    
    fig = px.line(
        df,
        x='fecha',
        y='monto',
        title="Evolución Mensual de Compras",
        markers=True,
        line_shape='spline',
        custom_data=['monto_formatted']
    )
    
    fig.update_layout(
        height=400,
        xaxis_title="Fecha",
        xaxis=dict(
            tickformat="%B %Y"
        ),
        yaxis_title="Monto (CRC)",
        hovermode="x unified"
    )
    
    fig.update_traces(
        line_color='#17becf',
        line_width=2,
        hovertemplate="<b>%{x|%B %Y}</b><br>Monto: %{customdata[0]}<br><extra></extra>"
    )
    
    # Format y-axis with Spanish number format
    max_monto_mensual = df['monto'].max()
    if max_monto_mensual >= 1e9:
        tickvals = [i * 1e9 for i in range(0, int(max_monto_mensual/1e9) + 2)]
        ticktext = [f'₡{v/1e9:.1f} mil M' for v in tickvals]
        fig.update_yaxes(tickvals=tickvals, ticktext=ticktext)
    elif max_monto_mensual >= 1e6:
        tickvals = [i * 1e6 for i in range(0, int(max_monto_mensual/1e6) + 2)]
        ticktext = [f'₡{v/1e6:.0f} M' for v in tickvals]
        fig.update_yaxes(tickvals=tickvals, ticktext=ticktext)
    
    st.plotly_chart(fig, use_container_width=True)

def show_encargados_chart(data):
    """Muestra gráfico de encargados/responsables"""
    st.markdown("### 👤 Encargados/Responsables")
    
    df = data.get('encargados', pd.DataFrame()).dropna()
    
    if df.empty:
        st.warning("No hay datos de encargados disponibles")
        return
    
    # Add formatted columns
    df = df.head(15).copy()
    df['monto_formatted'] = df['monto_total'].apply(format_currency_es)
    df['procedimientos_formatted'] = df['num_procedimientos'].apply(format_number_es)
    
    fig = px.bar(
        df,
        x='monto_total',
        y='nombre_encargado',
        orientation='h',
        title="Top 15 Encargados por Monto",
        color='monto_total',
        color_continuous_scale='Purples',
        custom_data=['monto_formatted', 'procedimientos_formatted']
    )
    
    fig.update_layout(
        height=500,
        xaxis_title="Monto (CRC)",
        yaxis_title="Encargado",
        showlegend=False
    )
    
    fig.update_traces(
        hovertemplate="<b>%{y}</b><br>Monto: %{customdata[0]}<br>Procedimientos: %{customdata[1]}<br><extra></extra>"
    )
    
    st.plotly_chart(fig, use_container_width=True)

def show_data_table(data):
    """Muestra tabla de datos"""
    st.markdown("### 📋 Detalle de Compras")
    
    selected_source = data.get('selected_source', 'Todos')
    
    fuente_where = ""
    fuente_params = ()
    if selected_source != 'Todos':
        fuente_where = " AND f.nombre_fuente = ?"
        fuente_params = (selected_source,)
    
    conn = sqlite3.connect(DB_PATH)
    query = f"""
        SELECT 
            t.año,
            pr.tipo_procedimiento,
            pr.objeto_contractual,
            p.categoria_producto,
            prov.nombre_proveedor,
            fc.monto_adjudicado,
            fc.numero_contrato,
            CASE fc.completado WHEN 1 THEN 'Sí' ELSE 'No' END as completado,
            f.nombre_fuente as fuente
        FROM fact_compras fc
        LEFT JOIN dim_tiempo t ON fc.tiempo_id = t.tiempo_id
        LEFT JOIN dim_procedimiento pr ON fc.procedimiento_id = pr.procedimiento_id
        LEFT JOIN dim_producto p ON fc.producto_id = p.producto_id
        LEFT JOIN dim_proveedor prov ON fc.proveedor_id = prov.proveedor_id
        LEFT JOIN dim_fuente f ON fc.fuente_id = f.fuente_id
        WHERE 1=1{fuente_where}
        ORDER BY fc.monto_adjudicado DESC
        LIMIT 100
    """
    df = pd.read_sql_query(query, conn, params=fuente_params)
    conn.close()
    
    # Format numeric columns for display
    df['monto_adjudicado'] = df['monto_adjudicado'].apply(format_currency_es)
    
    # Ensure numero_contrato is displayed as string to prevent scientific notation
    if 'numero_contrato' in df.columns:
        # Convert to string and remove .0 suffix if present (from float conversion in ETL)
        df['numero_contrato'] = df['numero_contrato'].apply(
            lambda x: str(x).rstrip('0').rstrip('.') if pd.notna(x) and str(x) != 'nan' else ''
        )
    
    # Filtros
    col1, col2 = st.columns(2)
    
    with col1:
        años = sorted(df['año'].dropna().unique())
        año_selected = st.multiselect("Filtrar por Año", años, default=años[:3] if len(años) > 3 else años)
    
    with col2:
        categorias = sorted(df['categoria_producto'].dropna().unique())
        cat_selected = st.multiselect("Filtrar por Categoría", categorias, default=categorias[:5])
    
    # Aplicar filtros
    if año_selected:
        df = df[df['año'].isin(año_selected)]
    if cat_selected:
        df = df[df['categoria_producto'].isin(cat_selected)]
    
    # Mostrar
    st.dataframe(
        df,
        use_container_width=True,
        height=400
    )
    
    # Descarga - use original data without formatting for CSV
    conn = sqlite3.connect(DB_PATH)
    df_original = pd.read_sql_query(query, conn, params=fuente_params)
    conn.close()
    
    csv = df_original.to_csv(index=False).encode('utf-8')
    st.download_button(
        "📥 Descargar CSV",
        csv,
        "insightcr_compras.csv",
        "text/csv"
    )

def main():
    """Función principal del dashboard"""
    
    # Header
    st.markdown("""
        <div class="title">🔍 InsightCR</div>
        <div class="subtitle">Plataforma de Análisis de Datos Abiertos - Costa Rica</div>
    """, unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("🎛️ Opciones")
    st.sidebar.markdown("---")
    
    # Source group selector (first level)
    source_groups = get_available_source_groups()
    selected_group = st.sidebar.selectbox(
        "📂 Seleccionar Grupo de Datos",
        source_groups,
        index=0,
        help="Seleccione INEC, CGR u otro grupo de datos"
    )
    
    # Dataset selector (second level) - depends on selected group
    if selected_group == 'Todos':
        # When "Todos" is selected, show all sources
        available_sources = get_available_sources()
    else:
        # When a specific group is selected, show only sources in that group
        available_sources = get_sources_for_group(selected_group)
        available_sources = ['Todos'] + available_sources
    
    selected_source = st.sidebar.selectbox(
        "📄 Seleccionar Dataset",
        available_sources,
        index=0,
        help="Filtrar datos por archivo fuente específico"
    )
    
    # Update session state
    st.session_state.selected_source = selected_source
    st.session_state.selected_group = selected_group
    
    # Get data profile for the selected source
    profile = get_source_data_profile(selected_source)
    
    # Determine available views based on data profile
    available_views = get_available_views(profile)
    
    if not available_views:
        st.warning("No hay datos disponibles para la selección actual.")
        return
    
    # Cargar datos con filtro de fuente
    data = load_data(selected_source)
    
    if data is None:
        st.error("""
        ## ⚠️ Base de datos no encontrada
        
        Por favor ejecute primero el proceso ETL:
        ```bash
        cd insightcr/src
        python etl.py
        ```
        """)
        return
    
    # Create dynamic menu based on available views
    view_titles = [get_view_title(v, profile) for v in available_views]
    
    # Menú de navegación dinámico
    menu = st.sidebar.radio(
        "Seleccionar Vista",
        view_titles
    )
    
    # Map title back to view name
    view_map = {get_view_title(v, profile): v for v in available_views}
    selected_view = view_map.get(menu, 'overview')
    
    # Mostrar contenido según selección
    if selected_view == 'overview':
        show_kpis(data)
        
        # Show charts based on available data
        col1, col2 = st.columns(2)
        with col1:
            if profile.get('has_años', False):
                show_evolution_chart(data)
        with col2:
            if profile.get('has_procedimientos', False):
                show_procedure_type_chart(data)
        
        if profile.get('has_categorias', False):
            show_category_chart(data)
        
    elif selected_view == 'evolucion_anual':
        show_evolution_chart(data)
        
    elif selected_view == 'evolucion_mensual':
        show_monthly_trend(data)
        
    elif selected_view == 'categorias':
        show_category_chart(data)
        
    elif selected_view == 'proveedores':
        show_providers_chart(data)
        
        if profile.get('has_proveedores', False):
            st.markdown("### 📊 Tabla de Proveedores")
            df = data['proveedores'].head(15).copy()
            if not df.empty:
                df['monto_total'] = df['monto_total'].apply(format_currency_es)
                df['num_contratos'] = df['num_contratos'].apply(format_number_es)
                st.dataframe(
                    df,
                    use_container_width=True
                )
        
    elif selected_view == 'procedimientos':
        show_procedure_type_chart(data)
        
    elif selected_view == 'encargados':
        show_encargados_chart(data)
        
    elif selected_view == 'datos':
        show_data_table(data)
    
    # Footer
    st.markdown("---")
    selected = data.get('selected_source', 'Todos')
    grupo = st.session_state.get('selected_group', 'Todos')
    grupo_text = f"Grupo: {grupo}" if grupo != 'Todos' else "Todos los grupos"
    fuente_text = f"Fuente: {selected}" if selected != 'Todos' else "Todas las fuentes"
    st.markdown(f"""
    <div style='text-align: center; color: #666;'>
        <p>InsightCR - Prototipo de Plataforma de Análisis de Datos Abiertos</p>
        <p>Datos: Costa Rica | {grupo_text} | {fuente_text}</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
