import pytest
import sqlite3
import json
from pathlib import Path
import sys
import os

# Add parent directory to path so we can import modules
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import db
from init_db import init_db
from mcp_server import search, insert, aggregate, get_database_schema, get_table_schema

@pytest.fixture(autouse=True)
def setup_database():
    # Initialize a fresh database before each test
    init_db()
    yield
    # Cleanup after test if needed
    if db.DB_PATH.exists():
        db.DB_PATH.unlink()

def test_search_valid():
    # Test valid search without filters
    res = json.loads(search("students"))
    assert len(res) == 5
    assert res[0]["name"] == "Alice Smith"
    
    # Test valid search with filters
    res_filtered = json.loads(search("students", filters={"cohort": "A1"}))
    assert len(res_filtered) == 3
    
    # Test valid search with complex filter
    res_complex = json.loads(search("students", filters={"score": {"operator": ">", "value": 90}}))
    assert len(res_complex) == 2

def test_search_invalid():
    # Invalid table
    res = search("invalid_table")
    assert "Error: Invalid table name" in res
    
    # Invalid column
    res = search("students", filters={"invalid_column": "value"})
    assert "Error: Invalid column" in res
    
    # Invalid operator
    res = search("students", filters={"score": {"operator": "INVALID", "value": 90}})
    assert "Error: Unsupported operator" in res

def test_insert_valid():
    new_student = {"name": "Frank", "cohort": "C3", "score": 85}
    res_str = insert("students", new_student)
    res = json.loads(res_str)
    
    assert res["name"] == "Frank"
    assert "id" in res
    
    # Verify it was inserted
    search_res = json.loads(search("students", filters={"name": "Frank"}))
    assert len(search_res) == 1
    assert search_res[0]["score"] == 85

def test_insert_invalid():
    # Invalid table
    res = insert("invalid_table", {"name": "Frank"})
    assert "Error: Invalid table name" in res
    
    # Invalid column
    res = insert("students", {"invalid_column": "value"})
    assert "Error: Invalid column" in res
    
    # Empty insert
    res = insert("students", {})
    assert "Error: Cannot insert empty data" in res

def test_aggregate_valid():
    # Simple count
    res_str = aggregate("students", "COUNT", "*")
    res = json.loads(res_str)
    assert res[0]["result"] == 5
    
    # Average score
    res_str = aggregate("students", "AVG", "score")
    res = json.loads(res_str)
    assert res[0]["result"] > 0
    
    # Group by cohort
    res_str = aggregate("students", "COUNT", "*", group_by="cohort")
    res = json.loads(res_str)
    assert len(res) == 2
    # Check that A1 has 3 and B2 has 2

def test_aggregate_invalid():
    # Invalid table
    res = aggregate("invalid_table", "COUNT", "*")
    assert "Error: Invalid table name" in res
    
    # Invalid column
    res = aggregate("students", "COUNT", "invalid_column")
    assert "Error: Invalid column" in res
    
    # Invalid function
    res = aggregate("students", "INVALID", "score")
    assert "Error: Unsupported aggregate function" in res

def test_resources():
    # Full database schema
    schema = get_database_schema()
    assert "CREATE TABLE students" in schema
    assert "CREATE TABLE courses" in schema
    
    # Single table schema
    table_schema = get_table_schema("students")
    assert "CREATE TABLE students" in table_schema
    assert "CREATE TABLE courses" not in table_schema
    
    # Invalid table schema
    invalid_schema = get_table_schema("invalid_table")
    assert "Error: Invalid table name" in invalid_schema
