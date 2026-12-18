
"""Execute validated, read-only SQL queries against SQLite and uploaded data."""

import sqlite3
from pathlib import Path

import pandas as pd
import sqlglot
from sqlglot import exp

from src.config import DB_PATH, MAX_ROWS


def validate_sql(sql: str) -> str:
    """Validate that SQL contains exactly one read-only query."""
    if not sql or not sql.strip():
        raise ValueError("SQL query cannot be empty.")

    statements = sqlglot.parse(sql, read="sqlite")

    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Exactly one SQL statement is allowed.")

    statement = statements[0]

    if not isinstance(statement, exp.Query):
        raise ValueError("Only SELECT queries are allowed.")

    forbidden_types = (
        exp.Insert,
        exp.Update,
        exp.Delete,
        exp.Drop,
        exp.Create,
        exp.Alter,
        exp.Merge,
        exp.Command,
    )

    for node in statement.walk():
        if isinstance(node, forbidden_types):
            raise ValueError("Write operations are not allowed.")

        if isinstance(node, exp.Select) and node.args.get("into"):
            raise ValueError("SELECT INTO is not allowed.")

    return sql.strip().rstrip(";")


def _execute_on_connection(
    connection: sqlite3.Connection,
    sql: str,
) -> pd.DataFrame:
    """Execute a validated query on an existing SQLite connection."""
    normalized_sql = validate_sql(sql)

    try:
        connection.execute("PRAGMA query_only = ON")
        cursor = connection.execute(normalized_sql)

        if cursor.description is None:
            raise ValueError("The query must return a result set.")

        columns = [description[0] for description in cursor.description]
        rows = cursor.fetchmany(MAX_ROWS + 1)

        return pd.DataFrame(rows[:MAX_ROWS], columns=columns)

    except sqlite3.Error as error:
        raise ValueError(f"SQL execution failed: {error}") from error


def execute_query(sql: str) -> pd.DataFrame:
    """Execute a read-only query against the existing shop.db database."""
    normalized_path = Path(DB_PATH).resolve().as_posix()
    connection = sqlite3.connect(
        f"file:{normalized_path}?mode=ro",
        uri=True,
    )

    try:
        return _execute_on_connection(connection, sql)
    finally:
        connection.close()


def execute_uploaded_query(
    sql: str,
    df: pd.DataFrame,
    table_name: str = "uploaded_data",
) -> pd.DataFrame:
    """Execute a read-only query against an uploaded DataFrame.

    The DataFrame is loaded into a temporary in-memory SQLite database.
    The uploaded file is not modified.
    """
    if df is None or df.empty:
        raise ValueError("The uploaded data is empty.")

    if not table_name.isidentifier():
        raise ValueError("Invalid table name.")

    connection = sqlite3.connect(":memory:")

    try:
        # Create the table before enabling query-only mode.
        df.to_sql(
            table_name,
            connection,
            index=False,
            if_exists="fail",
        )

        return _execute_on_connection(connection, sql)
    finally:
        connection.close()
