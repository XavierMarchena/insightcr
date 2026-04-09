# Testing Patterns

## Testing Strategies for InsightCR

### Test Organization

```
tests/
├── unit/
│   ├── test_module_name.py
│   └── test_another_module.py
├── integration/
│   ├── test_data_pipeline.py
│   └── test_query_flow.py
├── fixtures/
│   └── sample_data.csv
└── conftest.py
```

### Pytest Configuration (conftest.py)
```python
import pytest
import sqlite3
import pandas as pd
import os

@pytest.fixture
def test_db_path(tmp_path):
    """Create temporary test database."""
    db_path = tmp_path / "test_insightcr.db"
    conn = sqlite3.connect(str(db_path))
    yield str(db_path)
    conn.close()

@pytest.fixture
def sample_dataframe():
    """Create sample DataFrame for testing."""
    return pd.DataFrame({
        'column1': [1, 2, 3],
        'column2': ['a', 'b', 'c'],
        'amount': [100.0, 200.0, 300.0]
    })

@pytest.fixture
def db_connection(test_db_path):
    """Create database connection for tests."""
    conn = sqlite3.connect(test_db_path)
    yield conn
    conn.close()
```

### Unit Test Patterns

#### Test Function Structure
```python
import pytest
from src.module import function_to_test

class TestFunctionToTest:
    """Tests for function_to_test function."""
    
    def test_function_returns_expected_result(self):
        """Test happy path returns correct result."""
        result = function_to_test(input_value)
        assert result == expected_value
    
    def test_function_handles_none_input(self):
        """Test function handles None input gracefully."""
        result = function_to_test(None)
        assert result is None
    
    def test_function_raises_on_invalid_input(self):
        """Test function raises ValueError on invalid input."""
        with pytest.raises(ValueError):
            function_to_test(invalid_input)
```

#### Testing Database Operations
```python
def test_create_table(db_connection):
    """Test table creation."""
    cursor = db_connection.cursor()
    cursor.execute("""
        CREATE TABLE test_table (
            id INTEGER PRIMARY KEY,
            name TEXT
        )
    """)
    db_connection.commit()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()
    assert ('test_table',) in tables

def test_insert_and_select(db_connection):
    """Test data insertion and selection."""
    cursor = db_connection.cursor()
    cursor.execute("CREATE TABLE test (id INTEGER, value TEXT)")
    cursor.execute("INSERT INTO test VALUES (1, 'test')")
    db_connection.commit()
    
    cursor.execute("SELECT value FROM test WHERE id = 1")
    result = cursor.fetchone()
    assert result[0] == 'test'
```

### Integration Test Patterns

#### ETL Pipeline Test
```python
def test_etl_pipeline_completes(sample_csv_path, test_db_path):
    """Test ETL pipeline runs end-to-end."""
    from src.etl import run_etl
    
    config = {
        'source': sample_csv_path,
        'destination': test_db_path
    }
    
    run_etl(config)
    
    # Verify data loaded
    conn = sqlite3.connect(test_db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM fact_compras")
    count = cursor.fetchone()[0]
    conn.close()
    
    assert count > 0
```

#### Dashboard Load Test
```python
def test_dashboard_renders_without_error():
    """Test dashboard renders without errors."""
    from streamlit.testing.v1 import AppTest
    
    at = AppTest.from_file("src/app.py")
    at.run()
    
    assert not at.exception
```

### Coverage Requirements

#### Running Coverage
```bash
# Unit tests with coverage
pytest tests/unit/ --cov=src --cov-report=term-missing

# Generate HTML report
pytest --cov=src --cov-report=html --cov-report=xml
```

#### Coverage Targets
- **Minimum**: 80% code coverage
- **Critical paths**: 100% coverage
- Business logic functions: 100% coverage

### Test Naming Conventions
- `test_<module>_<function>_<scenario>`
- Examples:
  - `test_etl_extract_loads_data`
  - `test_nl_query_parses_spanish`
  - `test_dashboard_filters_by_year`

### Mocking Patterns
```python
from unittest.mock import patch, MagicMock

@patch('src.module.external_function')
def test_with_mock(mock_external):
    """Test function with mocked dependency."""
    mock_external.return_value = "mocked_value"
    
    result = function_that_uses_external()
    
    assert result == "mocked_value"
    mock_external.assert_called_once()
```

### Test Data Management
```python
# Use fixtures for reusable test data
@pytest.fixture
def sample_proveedores():
    """Sample proveedor data."""
    return [
        {'nombre': 'Empresa A', 'tipo': 'SA'},
        {'nombre': 'Empresa B', 'LTDA'}
    ]

def test_process_proveedores(sample_proveedores):
    """Test proveedor processing with fixture data."""
    result = process_proveedores(sample_proveedores)
    assert len(result) == 2
```
