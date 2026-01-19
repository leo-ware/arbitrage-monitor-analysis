"""Database connection and query execution helpers for PostgreSQL."""

import os
from pathlib import Path
from typing import Any
from typing import Literal as LiteralType

import polars as pl
import psycopg
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

PermissionsType = LiteralType["read", "read_write", "admin"]


def get_connection_string(permissions: PermissionsType = "read") -> str:
    """Get PostgreSQL connection string from environment variables.

    Args:
        permissions: Permissions for the connection string

    Returns:
        Connection string for PostgreSQL database

    Raises:
        ValueError: If POSTGRES_CONNECTION_STRING is not set
    """

    if permissions == "read":
        vname = "POSTGRES_CONNECTION_STRING_READONLY"
    elif permissions == "read_write":
        vname = "POSTGRES_CONNECTION_STRING_READWRITE"
    elif permissions == "admin":
        vname = "DATABASE_URL"
    else:
        raise ValueError(f"Invalid permissions: {permissions}")

    conn_string = os.getenv(vname)

    if not conn_string:
        raise ValueError(
            f"{vname} not found in environment variables. Please check your .env file."
        )
    return conn_string


def get_connection(permissions: PermissionsType = "read") -> psycopg.Connection:
    """Create a new database connection.

    Args:
        permissions: Permissions type for the connection

    Returns:
        Active PostgreSQL connection

    Raises:
        ValueError: If connection string is not configured
        psycopg.Error: If connection fails
    """
    conn_string = get_connection_string(permissions)
    return psycopg.connect(conn_string)


def execute_query(
    query: str,
    params: dict[str, Any] | None = None,
    permissions: PermissionsType = "read",
) -> pl.DataFrame:
    """Execute a SQL query and return results as a Polars DataFrame.

    Args:
        query: SQL query string
        params: Optional dictionary of query parameters
        permissions: Permissions type for the connection

    Returns:
        Polars DataFrame with query results

    Example:
        >>> df = execute_query("SELECT * FROM users WHERE age > %(min_age)s", {"min_age": 18})
        >>> print(df)
    """
    conn_string = get_connection_string(permissions)
    return pl.read_database_uri(query, uri=conn_string, execute_options=params)


def execute_sql_file(
    filepath: str | Path,
    params: dict[str, Any] | None = None,
    permissions: PermissionsType = "read",
) -> pl.DataFrame:
    """Execute a SQL file and return results as a Polars DataFrame.

    Args:
        filepath: Path to SQL file
        params: Optional dictionary of query parameters
        permissions: Permissions type for the connection

    Returns:
        Polars DataFrame with query results

    Raises:
        FileNotFoundError: If SQL file doesn't exist

    Example:
        >>> df = execute_sql_file("sql/queries/get_users.sql")
        >>> print(df)
    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"SQL file not found: {filepath}")

    query = filepath.read_text()
    return execute_query(query, params, permissions)


def execute_non_query(
    query: str,
    params: dict[str, Any] | None = None,
    permissions: PermissionsType = "read",
) -> None:
    """Execute a SQL statement that doesn't return results (INSERT, UPDATE, DELETE, DDL).

    Args:
        query: SQL statement string
        params: Optional dictionary of query parameters
        permissions: Permissions type for the connection

    Example:
        >>> execute_non_query("CREATE TABLE users (id SERIAL PRIMARY KEY, name TEXT)")
        >>> execute_non_query("INSERT INTO users (name) VALUES (%(name)s)", {"name": "Alice"})
    """
    with get_connection(permissions) as conn:
        with conn.cursor() as cur:
            # Type ignore: we intentionally accept dynamic queries for utility functions
            cur.execute(query, params)  # type: ignore[arg-type]
            conn.commit()


def execute_sql_file_non_query(
    filepath: str | Path,
    params: dict[str, Any] | None = None,
    permissions: PermissionsType = "read",
) -> None:
    """Execute a SQL file that doesn't return results (DDL, DML).

    Args:
        filepath: Path to SQL file
        params: Optional dictionary of query parameters
        permissions: Permissions type for the connection

    Raises:
        FileNotFoundError: If SQL file doesn't exist

    Example:
        >>> execute_sql_file_non_query("sql/schema/create_tables.sql")
    """
    filepath = Path(filepath)
    if not filepath.exists():
        raise FileNotFoundError(f"SQL file not found: {filepath}")

    query = filepath.read_text()
    execute_non_query(query, params, permissions)
