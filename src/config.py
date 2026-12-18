
"""Load project settings from the .env file."""

import os
from pathlib import Path

from dotenv import load_dotenv

# Find the root project folder (E:\NLSQL).
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Load environment variables from the project root.
load_dotenv(PROJECT_ROOT / ".env")

# Read the database path.
_raw_db_path = Path(os.getenv("DB_PATH", "data/shop.db"))

DB_PATH = str(
    _raw_db_path
    if _raw_db_path.is_absolute()
    else PROJECT_ROOT / _raw_db_path
)

# Gemini configuration.
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-3.8-flash",
)

# Query safety limits.
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
MAX_ROWS = int(os.getenv("MAX_ROWS", "500"))
