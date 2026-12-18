
"""Load CSV and Excel files into Pandas DataFrames."""

from pathlib import Path

import pandas as pd


SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}


def load_file(file) -> pd.DataFrame:
    """Load an uploaded CSV or Excel file into a DataFrame."""
    filename = Path(file.name)
    extension = filename.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            "Unsupported file format. Please upload a CSV or XLSX file."
        )

    if extension == ".csv":
        df = pd.read_csv(file)
    else:
        df = pd.read_excel(file, engine="openpyxl")

    if df.empty:
        raise ValueError("The uploaded file contains no data.")

    if len(df.columns) == 0:
        raise ValueError("The uploaded file has no columns.")

    # Normalize column names.
    df.columns = [str(column).strip() for column in df.columns]

    if any(not column for column in df.columns):
        raise ValueError("Column names cannot be empty.")

    if df.columns.duplicated().any():
        raise ValueError("The file contains duplicate column names.")

    return df


def get_dataframe_schema(df: pd.DataFrame) -> str:
    """Describe a DataFrame's columns and data types for SQL generation."""
    columns = []

    for column, dtype in df.dtypes.items():
        columns.append(f"  {column} {dtype}")

    return (
        "Table: uploaded_data\n"
        "Columns:\n"
        + "\n".join(columns)
    )
