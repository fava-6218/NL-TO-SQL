
"""Tests for SQL query validation."""

import pytest

from src.database import validate_sql


def test_valid_select_is_accepted():
    sql = validate_sql("SELECT product_name FROM products")
    assert sql == "SELECT product_name FROM products"


def test_valid_cte_is_accepted():
    sql = validate_sql(
        "WITH product_counts AS "
        "(SELECT COUNT(*) AS total FROM products) "
        "SELECT total FROM product_counts"
    )
    assert sql


def test_empty_sql_is_rejected():
    with pytest.raises(ValueError, match="cannot be empty"):
        validate_sql("")


def test_delete_is_rejected():
    with pytest.raises(ValueError, match="Only SELECT"):
        validate_sql("DELETE FROM products")


def test_insert_is_rejected():
    with pytest.raises(ValueError, match="Only SELECT"):
        validate_sql(
            "INSERT INTO products "
            "(product_name, category_id, price, stock_quantity) "
            "VALUES ('Test', 1, 100, 10)"
        )


def test_multiple_statements_are_rejected():
    with pytest.raises(ValueError, match="Exactly one"):
        validate_sql("SELECT 1; SELECT 2")


def test_select_into_is_rejected():
    with pytest.raises(ValueError):
        validate_sql("SELECT * INTO new_products FROM products")
