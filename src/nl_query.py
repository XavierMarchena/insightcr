#!/usr/bin/env python3
"""
InsightCR - Natural Language Query Module
Módulo de consulta en lenguaje natural usando OpenAI
"""

import streamlit as st
import sqlite3
import os
import re

# Configuration
DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'insightcr.db')

# Schema description for the LLM
SCHEMA_DESCRIPTION = """
Base de datos SQLite del proyecto InsightCR - Compras INEC Costa Rica

TABLAS:
1. dim_tiempo (tiempo_id, año, mes, trimestre, período)
2. dim_procedimiento (procedimiento_id, numero_procedimiento, tipo_procedimiento, objeto_contractual)
3. dim_producto (producto_id, codigo_bien_servicio, categoria_producto, linea)
4. dim_proveedor (proveedor_id, nombre_proveedor, tipo_entidad)
5. dim_encargado (encargado_id, nombre_encargado)
6. fact_compras (hecho_id, tiempo_id, procedimiento_id, producto_id, proveedor_id, encargado_id, monto_adjudicado, numero_contrato, completado)

RELACIONES:
- fact_compras.tiempo_id -> dim_tiempo.tiempo_id
- fact_compras.procedimiento_id -> dim_procedimiento.procedimiento_id
- fact_compras.producto_id -> dim_producto.producto_id
- fact_compras.proveedor_id -> dim_proveedor.proveedor_id
- fact_compras.encargado_id -> dim_encargado.encargado_id

IMPORTANT:
- Los montos están en colones costarricenses (CRC)
- categoria_producto contiene categorías como: 'Medicinas y productos médicos', 'Servicios profesionales', etc.
- tipo_procedimiento puede ser: 'Compra Directa', 'Licitación Abreviada', 'Licitación Pública'
- El campo 'monto_adjudicado' es la columna principal para sumas de dinero
"""

def get_schema_info():
    """Retorna información del esquema de la base de datos"""
    return SCHEMA_DESCRIPTION

def generate_sql_query(user_query: str, schema: str) -> str:
    """
    Genera una consulta SQL a partir de una pregunta en lenguaje natural
    Utiliza reglas predefinidas para consultas comunes
    """
    
    # Consultas predefinidas para casos comunes
    patterns = [
        # Patrones para proveedores
        (r'(?i).*mayor.*monto.*proveedor.*', 
         "SELECT pr.nombre_proveedor, SUM(fc.monto_adjudicado) as total FROM fact_compras fc JOIN dim_proveedor pr ON fc.proveedor_id = pr.proveedor_id GROUP BY pr.nombre_proveedor ORDER BY total DESC LIMIT 1"),
        
        (r'(?i).*top.*proveedores.*', 
         "SELECT pr.nombre_proveedor, SUM(fc.monto_adjudicado) as total FROM fact_compras fc JOIN dim_proveedor pr ON fc.proveedor_id = pr.proveedor_id WHERE pr.nombre_proveedor IS NOT NULL GROUP BY pr.nombre_proveedor ORDER BY total DESC LIMIT 10"),
        
        (r'(?i).*proveedores.*año\s*(\d{4}).*',
         "SELECT pr.nombre_proveedor, SUM(fc.monto_adjudicado) as total FROM fact_compras fc JOIN dim_proveedor pr ON fc.proveedor_id = pr.proveedor_id JOIN dim_tiempo t ON fc.tiempo_id = t.tiempo_id WHERE t.año = {year} GROUP BY pr.nombre_proveedor ORDER BY total DESC"),
        
        # Patrones para años
        (r'(?i).*año\s*(\d{4}).*',
         "SELECT t.año, SUM(fc.monto_adjudicado) as total, COUNT(*) as num_compras FROM fact_compras fc JOIN dim_tiempo t ON fc.tiempo_id = t.tiempo_id WHERE t.año = {year} GROUP BY t.año"),
        
        (r'(?i).*gasto.*total.*',
         "SELECT SUM(fc.monto_adjudicado) as monto_total, COUNT(*) as total_registros FROM fact_compras"),
        
        # Patrones para categorías
        (r'(?i).*categor.*',
         "SELECT p.categoria_producto, SUM(fc.monto_adjudicado) as total FROM fact_compras fc JOIN dim_producto p ON fc.producto_id = p.producto_id GROUP BY p.categoria_producto ORDER BY total DESC"),
        
        (r'(?i).*producto.*médico.*',
         "SELECT SUM(fc.monto_adjudicado) as total FROM fact_compras fc JOIN dim_producto p ON fc.producto_id = p.producto_id WHERE p.categoria_producto LIKE '%médico%'"),
        
        # Patrones para procedimientos
        (r'(?i).*tipo.*procedimiento.*',
         "SELECT pr.tipo_procedimiento, COUNT(*) as num, SUM(fc.monto_adjudicado) as total FROM fact_compras fc JOIN dim_procedimiento pr ON fc.procedimiento_id = pr.procedimiento_id GROUP BY pr.tipo_procedimiento"),
        
        # Patrones evolution temporal
        (r'(?i).*evolución.*año.*',
         "SELECT t.año, SUM(fc.monto_adjudicado) as total FROM fact_compras fc JOIN dim_tiempo t ON fc.tiempo_id = t.tiempo_id GROUP BY t.año ORDER BY t.año"),
        
        # Patrones por año específico
        (r'(?i).*2019.*',
         "SELECT SUM(fc.monto_adjudicado) as total FROM fact_compras fc JOIN dim_tiempo t ON fc.tiempo_id = t.tiempo_id WHERE t.año = 2019"),
        
        (r'(?i).*2020.*',
         "SELECT SUM(fc.monto_adjudicado) as total FROM fact_compras fc JOIN dim_tiempo t ON fc.tiempo_id = t.tiempo_id WHERE t.año = 2020"),
    ]
    
    # Buscar patrón coincidente
    for pattern, sql_template in patterns:
        match = re.search(pattern, user_query)
        if match:
            # Si hay grupos de captura, reemplazarlos
            if match.groups():
                sql = sql_template
                for i, group in enumerate(match.groups(), 1):
                    sql = sql.replace(f'{{{i}}}', str(group))
                return sql
            return sql_template
    
    # Si no hay coincidencia, retornar consulta genérica
    return None

def execute_nl_query(user_query: str, openai_key: str = None):
    """
    Ejecuta una consulta en lenguaje natural
    
    Args:
        user_query: Pregunta en lenguaje natural
        openai_key: Clave API de OpenAI (opcional)
    
    Returns:
        Tupla (resultado, sql_generada, error)
    """
    
    if not os.path.exists(DB_PATH):
        return None, "", "Base de datos no encontrada"
    
    # Intentar generar consulta SQL
    sql_query = generate_sql_query(user_query, SCHEMA_DESCRIPTION)
    
    if not sql_query:
        # Si no se pudo generar, intentar con OpenAI si hay clave
        if openai_key:
            try:
                import openai
                openai.api_key = openai_key
                
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": f"Eres un asistente que genera consultas SQL. Given this schema:\n{SCHEMA_DESCRIPTION}\n\nGenerate a SQL query for SQLite. Only return the SQL query, no explanation."},
                        {"role": "user", "content": user_query}
                    ],
                    temperature=0
                )
                
                sql_query = response.choices[0].message.content.strip()
                # Limpiar markdown si lo hay
                sql_query = sql_query.replace('```sql', '').replace('```', '').strip()
                
            except Exception as e:
                return None, "", f"Error con OpenAI: {str(e)}"
        else:
            return None, "", "No se pudo interpretar la consulta. Intente preguntas como:\n- ¿Cuál fue el proveedor con mayor monto?\n- ¿Cuánto se gastó en 2019?\n- ¿Cuáles son los top 5 proveedores?"
    
    # Ejecutar consulta
    try:
        conn = sqlite3.connect(DB_PATH)
        df = pd.read_sql_query(sql_query, conn)
        conn.close()
        
        return df, sql_query, None
        
    except Exception as e:
        return None, sql_query, f"Error al ejecutar consulta: {str(e)}"

def show_nl_query_interface():
    """Muestra la interfaz de consulta en lenguaje natural"""
    st.markdown("### 🔍 Consulta en Lenguaje Natural")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        query = st.text_input(
            "Escriba su pregunta en español:",
            placeholder="Ej: ¿Cuál fue el proveedor con mayor monto adjudicado en 2019?",
            key="nl_query_input"
        )
    
    with col2:
        use_openai = st.checkbox("Usar IA (OpenAI)", value=False)
    
    openai_key = None
    if use_openai:
        openai_key = st.text_input("API Key de OpenAI", type="password")
    
    if query:
        with st.spinner("Procesando consulta..."):
            result, sql, error = execute_nl_query(query, openai_key)
        
        if error:
            st.error(error)
        else:
            st.success("✅ Consulta procesada")
            
            # Mostrar SQL generada
            with st.expander("📝 Ver SQL generada"):
                st.code(sql, language="sql")
            
            # Mostrar resultados
            if result is not None and not result.empty:
                st.dataframe(result, use_container_width=True)
                
                # Intentar visualizar
                if len(result.columns) >= 2:
                    try:
                        # Detectar tipo de visualización
                        numeric_cols = result.select_dtypes(include=['number']).columns
                        
                        if len(numeric_cols) > 0:
                            import plotly.express as px
                            
                            first_num = numeric_cols[0]
                            first_cat = [c for c in result.columns if c != first_num][0]
                            
                            if len(result) <= 20:
                                fig = px.bar(result, x=first_cat, y=first_num, title="Resultado de consulta")
                                st.plotly_chart(fig, use_container_width=True)
                            else:
                                st.dataframe(result.head(20))
                    except:
                        st.dataframe(result)
            else:
                st.warning("No se encontraron resultados")
    
    # Mostrar ejemplos
    st.markdown("#### 💡 Ejemplos de consultas:")
    examples = [
        "¿Cuál fue el proveedor con mayor monto adjudicado?",
        "¿Cuánto se gastó en total?",
        "¿Cuáles son los top 5 proveedores?",
        "¿Cuánto se gastó en productos médicos?",
        "¿Cuál es la distribución por tipo de procedimiento?",
        "¿Cómo ha evolucionado el gasto por año?"
    ]
    
    cols = st.columns(2)
    for i, ex in enumerate(examples):
        with cols[i % 2]:
            st.markdown(f"- {ex}")

# Import pandas for execute function
import pandas as pd
