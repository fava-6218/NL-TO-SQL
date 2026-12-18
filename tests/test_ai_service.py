
"""Automated tests for the Gemini AI service."""

from unittest.mock import MagicMock, patch

import pytest

from src.ai_service import generate_sql


@patch("src.ai_service.genai.Client")
def test_generate_sql_returns_query(mock_client_class):
    """A successful Gemini response should return SQL."""
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client

    mock_client.models.generate_content.return_value.text = (
        "SELECT product_name, price "
        "FROM products ORDER BY price DESC LIMIT 5;"
    )

    with patch("src.ai_service.GEMINI_API_KEY", "test-api-key"):
        sql = generate_sql("Show the top 5 most expensive products")

    assert sql.startswith("SELECT")
    assert "FROM products" in sql
    assert "LIMIT 5" in sql

    mock_client.models.generate_content.assert_called_once()


@patch("src.ai_service.genai.Client")
def test_generate_sql_removes_markdown_fences(mock_client_class):
    """Markdown code fences should be removed from the response."""
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client

    mock_client.models.generate_content.return_value.text = (
        "```sql\nSELECT product_name FROM products\n```"
    )

    with patch("src.ai_service.GEMINI_API_KEY", "test-api-key"):
        sql = generate_sql("List product names")

    assert sql == "SELECT product_name FROM products"


def test_empty_question_is_rejected():
    """An empty question should not call the Gemini API."""
    with pytest.raises(ValueError, match="Question cannot be empty"):
        generate_sql("")


def test_missing_api_key_is_rejected():
    """The service should reject a missing API key."""
    with patch("src.ai_service.GEMINI_API_KEY", ""):
        with pytest.raises(ValueError, match="API key is missing"):
            generate_sql("List products")


@patch("src.ai_service.genai.Client")
def test_empty_model_response_is_rejected(mock_client_class):
    """An empty Gemini response should raise a ValueError."""
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client
    mock_client.models.generate_content.return_value.text = None

    with patch("src.ai_service.GEMINI_API_KEY", "test-api-key"):
        with pytest.raises(ValueError, match="empty SQL query"):
            generate_sql("List products")
