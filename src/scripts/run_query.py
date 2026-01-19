#!/usr/bin/env python3
"""Command line utility for running SQL queries against the PostgreSQL database.

This script provides a convenient way to execute SQL queries using the database
utilities from src/database.py. It supports different connection types (readonly,
readwrite, admin) and can execute queries from files, command line arguments, or stdin.

Examples:
    # Run a query from command line (admin connection)
    python scripts/run_query.py "SELECT * FROM market LIMIT 5"

    # Run a query with readonly connection
    python scripts/run_query.py --readonly "SELECT * FROM market"

    # Run a query from a file
    python scripts/run_query.py --file sql/queries/my_query.sql

    # Run a non-query (INSERT/UPDATE/DELETE/DDL)
    python scripts/run_query.py --non-query "INSERT INTO market (name) VALUES ('test')"

    # Read query from stdin
    echo "SELECT * FROM market" | python scripts/run_query.py --stdin
"""

import argparse
import os
import sys
from pathlib import Path

# Add src directory to path so we can import database module
sys.path.insert(0, str(Path(__file__).parent.parent))

from utils import database


def setup_connection_string(connection_type: str) -> None:
    """Set the appropriate connection string based on connection type.

    Args:
        connection_type: One of 'admin', 'readonly', 'readwrite'
    """
    if connection_type == "readonly":
        conn_string = os.getenv("POSTGRES_CONNECTION_STRING_READONLY")
        if not conn_string:
            print("Error: POSTGRES_CONNECTION_STRING_READONLY not found in environment", file=sys.stderr)
            sys.exit(1)
        os.environ["POSTGRES_CONNECTION_STRING"] = conn_string
    elif connection_type == "readwrite":
        conn_string = os.getenv("POSTGRES_CONNECTION_STRING_READWRITE")
        if not conn_string:
            print("Error: POSTGRES_CONNECTION_STRING_READWRITE not found in environment", file=sys.stderr)
            sys.exit(1)
        os.environ["POSTGRES_CONNECTION_STRING"] = conn_string
    elif connection_type == "admin":
        # Use DATABASE_URL for admin connection
        conn_string = os.getenv("DATABASE_URL")
        if not conn_string:
            print("Error: DATABASE_URL not found in environment", file=sys.stderr)
            sys.exit(1)
        os.environ["POSTGRES_CONNECTION_STRING"] = conn_string


def main():
    parser = argparse.ArgumentParser(
        description="Run SQL queries against the PostgreSQL database",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )

    # Connection type options
    conn_group = parser.add_mutually_exclusive_group()
    conn_group.add_argument(
        "--readonly",
        action="store_const",
        const="readonly",
        dest="connection_type",
        help="Use read-only connection"
    )
    conn_group.add_argument(
        "--readwrite",
        action="store_const",
        const="readwrite",
        dest="connection_type",
        help="Use read-write connection (no DROP/ALTER)"
    )
    conn_group.add_argument(
        "--admin",
        action="store_const",
        const="admin",
        dest="connection_type",
        help="Use admin connection (default)"
    )
    parser.set_defaults(connection_type="admin")

    # Query input options
    input_group = parser.add_mutually_exclusive_group(required=True)
    input_group.add_argument(
        "query",
        nargs="?",
        help="SQL query to execute"
    )
    input_group.add_argument(
        "--file",
        "-f",
        type=Path,
        help="Path to SQL file to execute"
    )
    input_group.add_argument(
        "--stdin",
        action="store_true",
        help="Read query from stdin"
    )

    # Query type options
    parser.add_argument(
        "--non-query",
        action="store_true",
        help="Execute as non-query (INSERT/UPDATE/DELETE/DDL) - doesn't return results"
    )

    # Output options
    parser.add_argument(
        "--format",
        choices=["table", "csv", "json"],
        default="table",
        help="Output format (default: table)"
    )

    args = parser.parse_args()

    # Set up the connection string based on connection type
    setup_connection_string(args.connection_type)

    # Get the query
    query = None
    if args.query:
        query = args.query
    elif args.file:
        if not args.file.exists():
            print(f"Error: File not found: {args.file}", file=sys.stderr)
            sys.exit(1)
        query = args.file.read_text()
    elif args.stdin:
        query = sys.stdin.read()

    if not query or not query.strip():
        print("Error: Empty query", file=sys.stderr)
        sys.exit(1)

    # Execute the query
    try:
        if args.non_query:
            database.execute_non_query(query)
            print("Query executed successfully")
        else:
            df = database.execute_query(query)

            # Output results in the specified format
            if args.format == "table":
                print(df)
            elif args.format == "csv":
                print(df.write_csv())
            elif args.format == "json":
                print(df.write_json())

    except Exception as e:
        print(f"Error executing query: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
