import sqlite3
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DB_PATH = Path(__file__).parent / "database.db"

ALLOWED_TABLES = {
    "students": ["id", "name", "cohort", "score"],
    "courses": ["id", "title", "credits"],
    "enrollments": ["id", "student_id", "course_id", "grade"]
}

ALLOWED_OPERATORS = ["=", "!=", ">", "<", ">=", "<=", "LIKE"]
ALLOWED_AGGREGATES = ["COUNT", "AVG", "SUM", "MIN", "MAX"]

def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def validate_table(table_name: str) -> None:
    if table_name not in ALLOWED_TABLES:
        raise ValueError(f"Invalid table name: {table_name}")

def validate_column(table_name: str, column_name: str) -> None:
    validate_table(table_name)
    if column_name not in ALLOWED_TABLES[table_name]:
        raise ValueError(f"Invalid column '{column_name}' for table '{table_name}'")

def search(table: str, filters: Optional[Dict[str, Any]] = None, order_by: Optional[str] = None, limit: int = 50, offset: int = 0) -> List[Dict[str, Any]]:
    validate_table(table)
    query = f"SELECT * FROM {table}"
    params = []
    
    if filters:
        conditions = []
        for col, val in filters.items():
            if isinstance(val, dict):
                # Expected format: {"operator": ">", "value": 10}
                op = val.get("operator", "=").upper()
                if op not in ALLOWED_OPERATORS:
                    raise ValueError(f"Unsupported operator: {op}")
                value = val.get("value")
            else:
                op = "="
                value = val
                
            validate_column(table, col)
            conditions.append(f"{col} {op} ?")
            params.append(value)
            
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
            
    if order_by:
        # Expected format: "column ASC" or "column DESC"
        parts = order_by.strip().split()
        col = parts[0]
        direction = "ASC"
        if len(parts) > 1 and parts[1].upper() in ["ASC", "DESC"]:
            direction = parts[1].upper()
            
        validate_column(table, col)
        query += f" ORDER BY {col} {direction}"
        
    query += " LIMIT ? OFFSET ?"
    params.extend([limit, offset])
    
    from contextlib import closing
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        return [dict(row) for row in cursor.fetchall()]

def insert(table: str, data: Dict[str, Any]) -> Dict[str, Any]:
    validate_table(table)
    if not data:
        raise ValueError("Cannot insert empty data")
        
    columns = []
    values = []
    placeholders = []
    
    for col, val in data.items():
        validate_column(table, col)
        columns.append(col)
        values.append(val)
        placeholders.append("?")
        
    query = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(placeholders)})"
    
    from contextlib import closing
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute(query, values)
        # Fetch the inserted row (assuming 'id' is auto-incremented primary key)
        rowid = cursor.lastrowid
        if "id" in ALLOWED_TABLES[table]:
            cursor.execute(f"SELECT * FROM {table} WHERE id = ?", (rowid,))
            row = cursor.fetchone()
            if row:
                conn.commit()
                return dict(row)
        conn.commit()
        return data

def aggregate(table: str, agg_func: str, column: str, group_by: Optional[str] = None) -> List[Dict[str, Any]]:
    validate_table(table)
    agg_func = agg_func.upper()
    if agg_func not in ALLOWED_AGGREGATES:
        raise ValueError(f"Unsupported aggregate function: {agg_func}")
        
    if column != "*":
        validate_column(table, column)
        
    if group_by:
        validate_column(table, group_by)
        query = f"SELECT {group_by}, {agg_func}({column}) as result FROM {table} GROUP BY {group_by}"
    else:
        query = f"SELECT {agg_func}({column}) as result FROM {table}"
        
    from contextlib import closing
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        cursor.execute(query)
        return [dict(row) for row in cursor.fetchall()]

def get_schema(table: Optional[str] = None) -> str:
    from contextlib import closing
    with closing(get_connection()) as conn:
        cursor = conn.cursor()
        if table:
            validate_table(table)
            cursor.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,))
            row = cursor.fetchone()
            if row:
                return row['sql']
            return f"Table {table} not found."
        else:
            cursor.execute("SELECT name, sql FROM sqlite_master WHERE type='table'")
            schemas = []
            for row in cursor.fetchall():
                if row['name'] != 'sqlite_sequence':
                    schemas.append(f"-- Table: {row['name']}\n{row['sql']}")
            return "\n\n".join(schemas)
