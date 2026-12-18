
import sqlite3
from src.config import DB_PATH

with sqlite3.connect(DB_PATH) as connection:
    tables = connection.execute(
        "SELECT name FROM sqlite_master "
        "WHERE type = 'table' ORDER BY name"
    ).fetchall()

    print("Database tables:")
    for (table_name,) in tables:
        print("-", table_name)
