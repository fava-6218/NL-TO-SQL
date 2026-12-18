
"""Automated tests for the database execution module."""

import pytest

from src.config import MAX_ROWS
from src.database import execute_query


def test_select_query_returns_dataframe():
    """A valid SELECT query should return a DataFrame."""
    result = execute_query(
        "SELECT product_name FROM products LIMIT 3"
    )

    assert len(result) == 3
    assert "product_name" in result.columns


def test_empty_query_is_rejected():
    """Empty SQL should raise a ValueError."""
    with pytest.raises(ValueError, match="cannot be empty"):
        execute_query("")


def test_delete_query_is_rejected():
    """DELETE operations must not be allowed."""
    with pytest.raises(ValueError, match="Only SELECT"):
        execute_query("DELETE FROM products")


def test_multiple_statements_are_rejected():
    """Multiple SQL statements must not be allowed."""
    with pytest.raises(ValueError, match="Exactly one"):
        execute_query("SELECT 1; SELECT 2")


def test_result_row_limit_is_enforced():
    """Results must not exceed the configured row limit."""
    result = execute_query(
        """
        WITH RECURSIVE numbers(n) AS (
            SELECT 1
            UNION ALL
            SELECT n + 1 FROM numbers WHERE n < 600
        )
        SELECT n FROM numbers
        """
    )

    assert len(result) <= MAX_ROWS
    assert len(result) == MAX_ROWS
