# Python Patterns

## Best Practices for InsightCR

### Data Processing Patterns

#### DataFrame Operations
```python
def clean_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    """Clean and normalize DataFrame.
    
    Args:
        df: Input DataFrame.
    
    Returns:
        Cleaned DataFrame.
    """
    df_clean = df.copy()
    df_clean = df_clean.dropna(subset=['required_column'])
    df_clean['normalized'] = df_clean['column'].str.strip().str.lower()
    return df_clean
```

#### Error Handling
```python
def safe_parse(value: str) -> Optional[float]:
    """Safely parse string to float.
    
    Args:
        value: String to parse.
    
    Returns:
        Float value or None if parsing fails.
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return None
```

### Database Patterns

#### Connection Management
```python
from contextlib import contextmanager

@contextmanager
def get_db_connection(db_path: str) -> sqlite3.Connection:
    """Context manager for database connections.
    
    Args:
        db_path: Path to SQLite database.
    
    Yields:
        Database connection.
    """
    conn = sqlite3.connect(db_path)
    try:
        yield conn
    finally:
        conn.close()
```

#### Query Execution
```python
def execute_query(conn: sqlite3.Connection, query: str, 
                  params: tuple = None) -> list:
    """Execute SQL query and return results.
    
    Args:
        conn: Database connection.
        query: SQL query string.
        params: Query parameters (optional).
    
    Returns:
        List of result rows.
    """
    cursor = conn.cursor()
    if params:
        cursor.execute(query, params)
    else:
        cursor.execute(query)
    return cursor.fetchall()
```

### Streamlit Patterns

#### Page Configuration
```python
import streamlit as st

st.set_page_config(
    page_title="InsightCR - Title",
    page_icon="📊",
    layout="wide"
)
```

#### Sidebar Navigation
```python
st.sidebar.title("App Title")
menu = st.sidebar.radio(
    "Navigation",
    ["Option 1", "Option 2", "Option 3"]
)
```

### ETL Patterns

#### Pipeline Structure
```python
def run_etl_pipeline(config: dict) -> None:
    """Execute complete ETL pipeline.
    
    Args:
        config: Pipeline configuration.
    """
    # Extract
    raw_data = extract_data(config['source'])
    
    # Transform
    cleaned_data = transform_data(raw_data)
    
    # Load
    load_data(cleaned_data, config['destination'])
```

### Logging Patterns
```python
import logging

logger = logging.getLogger(__name__)

def process_data(data: pd.DataFrame) -> pd.DataFrame:
    """Process data with logging.
    
    Args:
        data: Input DataFrame.
    
    Returns:
        Processed DataFrame.
    """
    logger.info(f"Processing {len(data)} records")
    try:
        result = transform(data)
        logger.info(f"Successfully processed {len(result)} records")
        return result
    except Exception as e:
        logger.error(f"Processing failed: {e}")
        raise
```

### Configuration Patterns
```python
import os
from dataclasses import dataclass

@dataclass
class AppConfig:
    """Application configuration."""
    db_path: str
    data_path: str
    log_level: str = "INFO"
    
    @classmethod
    def from_env(cls) -> 'AppConfig':
        """Create config from environment variables."""
        return cls(
            db_path=os.getenv('DB_PATH', 'data/insightcr.db'),
            data_path=os.getenv('DATA_PATH', 'data/'),
            log_level=os.getenv('LOG_LEVEL', 'INFO')
        )
```
