
"""Streamlit interface for the NL-to-SQL Analyst."""

import streamlit as st

from src.ai_service import generate_sql
from src.database import (
    execute_query,
    execute_uploaded_query,
    validate_sql,
)
from src.file_loader import load_file, get_dataframe_schema


def main() -> None:
    """Display the natural-language query interface."""
    st.set_page_config(
        page_title="NL-to-SQL Analyst",
        page_icon="📊",
        layout="wide",
    )

    st.title("NL-to-SQL Analyst")
    st.write(
        "Ask questions about your e-commerce database or upload "
        "a CSV or Excel file to analyze your own data."
    )

    st.subheader("Choose Your Data Source")

    data_source = st.radio(
        "Data source",
        ["Existing E-commerce Database", "Upload CSV/Excel"],
        horizontal=True,
    )

    uploaded_df = None

    if data_source == "Upload CSV/Excel":
        uploaded_file = st.file_uploader(
            "Upload a CSV or Excel file",
            type=["csv", "xlsx"],
        )

        if uploaded_file is not None:
            try:
                uploaded_df = load_file(uploaded_file)

                st.success(f"Loaded: {uploaded_file.name}")

                st.write(
                    f"Rows: {len(uploaded_df)} | "
                    f"Columns: {len(uploaded_df.columns)}"
                )

                with st.expander("Preview uploaded data"):
                    st.dataframe(
                        uploaded_df.head(10),
                        use_container_width=True,
                    )

            except Exception as error:
                st.error(f"Could not load file: {error}")
                return

    question = st.text_input(
        "Enter your question",
        placeholder="Show the top 5 most expensive products",
    )

    if st.button("Generate and Run SQL", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
            return

        if data_source == "Upload CSV/Excel" and uploaded_df is None:
            st.warning("Please upload a CSV or Excel file first.")
            return

        try:
            if data_source == "Upload CSV/Excel":
                schema = get_dataframe_schema(uploaded_df)

                with st.spinner("Generating SQL for uploaded data..."):
                    generated_sql = generate_sql(
                        question,
                        uploaded_schema=schema,
                    )
            else:
                with st.spinner("Generating SQL with Gemini..."):
                    generated_sql = generate_sql(question)

            st.subheader("Generated SQL")
            st.code(generated_sql, language="sql")

            validated_sql = validate_sql(generated_sql)

            with st.spinner("Executing SQL query..."):
                if data_source == "Upload CSV/Excel":
                    results = execute_uploaded_query(
                        validated_sql,
                        uploaded_df,
                    )
                else:
                    results = execute_query(validated_sql)

            st.subheader("Query Results")
            st.dataframe(results, use_container_width=True)

            st.success(
                f"Query executed successfully. "
                f"{len(results)} row(s) returned."
            )

        except ValueError as error:
            st.error(f"Query rejected or failed: {error}")

        except Exception as error:
            st.error(
                "An unexpected error occurred while processing "
                "your question."
            )
            st.exception(error)


if __name__ == "__main__":
    main()
