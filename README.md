# InsightCR - Plataforma de Análisis de Datos Abiertos

Prototipo de plataforma de análisis de datos abiertos para el Instituto Nacional de Estadística y Censos (INEC) de Costa Rica.

## 🚀 Inicio Rápido

### Requisitos

- Python 3.11+
- Windows, macOS o Linux

### Instalación

1. **Clonar o copiar el proyecto**

2. **Instalar dependencias:**
```bash
cd insightcr
pip install -r requirements.txt
```

3. **Ejecutar el proceso ETL:**
```bash
cd src
python etl.py
```

4. **Iniciar el dashboard:**
```bash
streamlit run src/app.py
```

5. **Abrir en navegador:**
```
http://localhost:8501
```

## 📊 Características

### Dashboard Principal
- **KPI Cards**: Métricas clave de compras institucionales
- **Evolución Temporal**: Gráfico de tendencia por año
- **Categorías**: Distribución por tipo de producto
- **Proveedores**: Análisis de concentración
- **Tabla Detallada**: Datos filtrables y exportables

### Consulta en Lenguaje Natural
- Preguntas en español interpretadas automáticamente
- Generación de consultas SQL
- Visualización de resultados

## 📁 Estructura del Proyecto

```
insightcr/
├── requirements.txt          # Dependencias Python
├── README.md                 # Este archivo
├── data/
│   └── insightcr.db        # Base de datos SQLite
├── src/
│   ├── etl.py              # Proceso ETL
│   ├── dashboard.py        # Dashboard principal
│   ├── nl_query.py         # Módulo de consulta NL
│   └── app.py             # Aplicación principal
└── figures/
    └── architecture.mmd    # Diagramas
```

## 🔧 Uso del Sistema

### Dashboard
Navegue por las diferentes vistas usando el menú lateral:
- Dashboard Principal
- Análisis Temporal
- Categorías
- Proveedores
- Procedimientos
- Datos Detallados

### Consulta en Lenguaje Natural
Acceda a "Consulta en Lenguaje Natural" y pregunte:
- "¿Cuál fue el proveedor con mayor monto?"
- "¿Cuánto se gastó en 2019?"
- "¿Cuáles son los top 5 proveedores?"

## 📄 Datos

El sistema utiliza datos de compras institucionales del INEC Costa Rica (2016-2021) disponibles en el portal de datos abiertos.

## 🛠️ Tecnologías

- **Python 3.11+**: Lenguaje principal
- **SQLite**: Base de datos del warehouse
- **Pandas**: Manipulación de datos
- **Streamlit**: Interfaz web
- **Plotly**: Visualizaciones interactivas

## 📋 Licencia

Este es un proyecto académico desarrollado para fines educativos.
