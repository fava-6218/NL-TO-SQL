
from src.ai_service import generate_sql
from src.database import validate_sql, execute_query

question = "Show the top 5 most expensive products"

try:
    print("Question:", question)

    sql = generate_sql(question)
    print("\nGenerated SQL:")
    print(sql)

    validated_sql = validate_sql(sql)
    print("\nSQL validation: PASS")

    results = execute_query(validated_sql)
    print("\nQuery results:")
    print(results.to_string(index=False))

    print("\nPASS: Complete NL-to-SQL workflow succeeded.")

except Exception as error:
    print(f"\nWorkflow failed: {type(error).__name__}: {error}")
