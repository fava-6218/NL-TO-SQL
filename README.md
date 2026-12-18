
# NL-to-SQL Analyst

## Project Overview

NL-to-SQL Analyst is an AI-powered data analytics application that converts natural-language questions into SQL queries and presents the results as tables, charts, and plain-English explanations.

## Tech Stack

- Python
- SQLite
- Google Gemini API
- Streamlit
- Pandas
- Plotly
- SQLGlot
- Pytest

## Planned Features

- Convert English questions into SQL.
- Validate queries before execution.
- Execute queries using read-only database access.
- Automatically visualize query results.
- Explain results in simple English.
- Support CSV uploads and follow-up questions.
- Evaluate SQL-generation accuracy using benchmark questions.

## Project Status

Phase 1: Project setup and configuration.

Further features will be implemented incrementally.

## Setup

1. Create and activate a Python virtual environment.
2. Install dependencies using `pip install -r requirements.txt`.
3. Configure environment variables in `.env`.
4. Generate the sample database.
5. Start the application using `streamlit run app.py`.

## Safety

The planned query pipeline will use SQL validation, read-only database connections, row limits, and query timeouts.
