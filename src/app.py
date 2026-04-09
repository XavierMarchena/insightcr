#!/usr/bin/env python3
"""
InsightCR - Main Application
Combina dashboard y consulta en lenguaje natural
"""

import streamlit as st
from dashboard import main as show_dashboard
from nl_query import show_nl_query_interface
import os

# Page config
st.set_page_config(
    page_title="InsightCR - Análisis de Compras INEC",
    page_icon="📊",
    layout="wide"
)

def main():
    """Aplicación principal"""
    
    # Sidebar
    st.sidebar.title("🔍 InsightCR")
    st.sidebar.markdown("---")
    
    # Menú
    menu = st.sidebar.radio(
        "Navegación",
        ["📊 Dashboard", "💬 Consulta en Lenguaje Natural", "⚙️ Configuración"]
    )
    
    if menu == "📊 Dashboard":
        show_dashboard()
        
    elif menu == "💬 Consulta en Lenguaje Natural":
        st.title("💬 Consulta en Lenguaje Natural")
        st.markdown("""
        ## Asistente de Análisis de Datos
        
        Haga preguntas en español sobre los datos de compras del INEC y obtenga respuestas instantáneas.
        
        El sistema interpretará su pregunta y generará consultas SQL automáticamente.
        """)
        show_nl_query_interface()
        
    elif menu == "⚙️ Configuración":
        st.title("⚙️ Configuración")
        
        st.markdown("### Acerca de InsightCR")
        st.markdown("""
        **InsightCR** es un prototipo de plataforma de análisis de datos abiertos 
        desarrollado para el Instituto Nacional de Estadística y Censos de Costa Rica.
        
        **Características:**
        - Almacén de datos con esquema de estrella
        - Visualizaciones interactivas
        - Consulta en lenguaje natural
        - Ejecución local sin dependencias de nube
        """)
        
        st.markdown("### Requisitos")
        st.code("""
# Instalar dependencias
pip install -r requirements.txt

# Ejecutar ETL
python src/etl.py

# Iniciar dashboard
streamlit run src/app.py
        """)
        
        # Verificar base de datos
        db_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'insightcr.db')
        if os.path.exists(db_path):
            st.success("✅ Base de datos encontrada")
        else:
            st.warning("⚠️ Base de datos no encontrada. Ejecute primero ETL.")

if __name__ == "__main__":
    main()
