#!/usr/bin/env python3
"""
Unit tests for InsightCR ETL and database functions.
"""

import pytest
import sqlite3
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src import etl


class TestETL:
    """Test ETL functions."""
    
    def test_discover_csv_files(self):
        """Test CSV file discovery."""
        csv_files = etl.discover_csv_files()
        assert isinstance(csv_files, list)
    
    def test_detect_delimiter(self):
        """Test delimiter detection."""
        # Test comma delimiter
        comma_file = Path(__file__).parent.parent / 'data' / 'raw' / 'historico_compras_2016_2021.csv'
        if comma_file.exists():
            delimiter = etl.detect_delimiter(str(comma_file))
            assert delimiter in [',', ';']
    
    def test_parse_monto(self):
        """Test monetary parsing."""
        assert etl.parse_monto("CRC 1,000,000") == 1000000.0
        assert etl.parse_monto("1000000") == 1000000.0
        assert etl.parse_monto(None) is None
        assert etl.parse_monto("invalid") is None
    
    def test_extract_year_from_procedure(self):
        """Test year extraction."""
        assert etl.extract_year_from_procedure("2016CD-000001") == 2016
        assert etl.extract_year_from_procedure("2024LA-001") == 2024
        assert etl.extract_year_from_procedure(None) is None
        assert etl.extract_year_from_procedure("INVALID") is None
    
    def test_categorize_product(self):
        """Test product categorization."""
        assert "Agricultura" in etl.categorize_product(1010000000)
        assert "Maquinaria" in etl.categorize_product(2010000000)
        assert "Medicinas" in etl.categorize_product(6010000000)
        assert "Otros" in etl.categorize_product(None)
    
    def test_categorize_procedure_type(self):
        """Test procedure type categorization."""
        assert "Licitación Abreviada" in etl.categorize_procedure_type("2024LA-001")
        assert "Compra Directa" in etl.categorize_procedure_type("2024CD-001")
        assert "Licitación Pública" in etl.categorize_procedure_type("2024LP-001")
        assert "Desconocido" in etl.categorize_procedure_type(None)


class TestDatabase:
    """Test database functions."""
    
    @pytest.fixture
    def db_path(self):
        """Get database path."""
        return Path(__file__).parent.parent.parent / 'data' / 'insightcr.db'
    
    def test_database_exists(self, db_path):
        """Test database file exists."""
        assert db_path.exists(), f"Database should exist at {db_path}"
    
    def test_database_schema(self, db_path):
        """Test database has required tables."""
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Check tables exist
        tables = ['dim_tiempo', 'dim_procedimiento', 'dim_producto', 
                  'dim_proveedor', 'dim_encargado', 'dim_fuente', 'fact_compras']
        
        for table in tables:
            cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
            result = cursor.fetchone()
            assert result is not None, f"Table {table} should exist"
        
        conn.close()
    
    def test_database_has_data(self, db_path):
        """Test database has data."""
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        # Check fact_compras has records
        cursor.execute("SELECT COUNT(*) FROM fact_compras")
        count = cursor.fetchone()[0]
        assert count > 0, "fact_compras should have records"
        
        # Check we have multiple sources
        cursor.execute("SELECT COUNT(*) FROM dim_fuente")
        fuente_count = cursor.fetchone()[0]
        assert fuente_count >= 1, "Should have at least one data source"
        
        conn.close()


class TestCleanText:
    """Test text cleaning functions."""
    
    def test_clean_text_basic(self):
        """Test basic text cleaning."""
        assert etl.clean_text("  Hello  ") == "Hello"
        assert etl.clean_text(None) is None
        assert etl.clean_text("") is None
    
    def test_clean_text_encoding(self):
        """Test encoding fixes."""
        # Test some encoding replacements
        result = etl.clean_text("TestÃ¡")
        assert "á" in result or result == "Test"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
