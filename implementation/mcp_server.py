import json
from typing import Any, Dict, Optional
from fastmcp import FastMCP
import db

mcp = FastMCP("sqlite-lab")

@mcp.tool()
def search(table: str, filters: Optional[Dict[str, Any]] = None, order_by: Optional[str] = None, limit: int = 50, offset: int = 0) -> str:
    """
    Search for records in a database table.
    
    Args:
        table: Name of the table (students, courses, enrollments).
        filters: Dictionary of column names to filter values. E.g. {"cohort": "A1"} or {"score": {"operator": ">", "value": 90}}.
        order_by: Column to order by, optionally with ASC/DESC. E.g. "score DESC".
        limit: Maximum number of rows to return (default 50).
        offset: Number of rows to skip (default 0).
    """
    try:
        results = db.search(table, filters, order_by, limit, offset)
        return json.dumps(results, indent=2)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def insert(table: str, data: Dict[str, Any]) -> str:
    """
    Insert a new record into a database table.
    
    Args:
        table: Name of the table (students, courses, enrollments).
        data: Dictionary of column names to values. E.g. {"name": "Frank", "cohort": "C3", "score": 85}.
    """
    try:
        result = db.insert(table, data)
        return json.dumps(result, indent=2)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.tool()
def aggregate(table: str, agg_func: str, column: str, group_by: Optional[str] = None) -> str:
    """
    Compute aggregate metrics on a table.
    
    Args:
        table: Name of the table (students, courses, enrollments).
        agg_func: Aggregate function to use (COUNT, AVG, SUM, MIN, MAX).
        column: Column to aggregate on (use "*" for COUNT(*)).
        group_by: Optional column to group the results by.
    """
    try:
        results = db.aggregate(table, agg_func, column, group_by)
        return json.dumps(results, indent=2)
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.resource("schema://database")
def get_database_schema() -> str:
    """
    Get the full SQLite database schema.
    """
    try:
        return db.get_schema()
    except Exception as e:
        return f"Error: {str(e)}"

@mcp.resource("schema://table/{table_name}")
def get_table_schema(table_name: str) -> str:
    """
    Get the schema for a specific database table.
    """
    try:
        return db.get_schema(table_name)
    except Exception as e:
        return f"Error: {str(e)}"

if __name__ == "__main__":
    mcp.run()
