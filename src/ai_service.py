
"""Generate SQL queries using the Gemini API."""

from google import genai

from src.config import GEMINI_API_KEY, GEMINI_MODEL
from src.schema import get_schema


def generate_sql(
    question: str,
    uploaded_schema: str | None = None,
) -> str:
    """Convert a natural-language question into a SQL query.

    If uploaded_schema is provided, generate SQL for the uploaded data.
    Otherwise, use the existing e-commerce database schema.
    """
    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    if not GEMINI_API_KEY:
        raise ValueError(
            "Gemini API key is missing. Add GEMINI_API_KEY to your .env file."
        )

    schema = uploaded_schema if uploaded_schema else get_schema()

    prompt = f"""
You are an expert SQLite query generator.

Convert the user's question into exactly one valid, read-only
SQLite SELECT query.

DATABASE SCHEMA:
{schema}

RULES:
1. Return only SQL, without Markdown fences or explanations.
2. Generate exactly one SQL query.
3. Only use SELECT statements or read-only CTEs.
4. Never generate INSERT, UPDATE, DELETE, DROP, CREATE, or ALTER.
5. Use only tables and columns present in the supplied schema.
6. Do not assume columns or relationships that are not provided.
7. Do not include a trailing explanation.

USER QUESTION:
{question}
"""

    client = genai.Client(api_key=GEMINI_API_KEY)

    response = client.models.generate_content(
        model=GEMINI_MODEL,
        contents=prompt,
    )

    sql = (response.text or "").strip()

    # Remove Markdown fences if the model returns them.
    if sql.startswith("```"):
        lines = sql.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        sql = "\n".join(lines).strip()

    if not sql:
        raise ValueError("Gemini returned an empty SQL query.")

    return sql
