
"""Utilities for inspecting the SQLite database schema."""

import sqlite3

from src.config import DB_PATH


def get_schema() -> str:
    """Return tables, columns, and foreign-key relationships."""
    with sqlite3.connect(DB_PATH) as connection:
        tables = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
              AND name NOT LIKE 'sqlite_%'
            ORDER BY name
            """
        ).fetchall()

        schema_parts = []

        for (table_name,) in tables:
            schema_parts.append(f"Table: {table_name}")

            columns = connection.execute(
                f"PRAGMA table_info('{table_name}')"
            ).fetchall()

            for column in columns:
                name = column[1]
                data_type = column[2]
                primary_key = " PRIMARY KEY" if column[5] else ""
                schema_parts.append(
                    f"  - {name}: {data_type}{primary_key}"
                )

            foreign_keys = connection.execute(
                f"PRAGMA foreign_key_list('{table_name}')"
            ).fetchall()

            for fk in foreign_keys:
                schema_parts.append(
                    f"  - FOREIGN KEY ({fk[3]}) REFERENCES "
                    f"{fk[2]}({fk[4]})"
                )

            schema_parts.append("")

        return "\n".join(schema_parts).strip()
