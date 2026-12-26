import asyncio
from app.db import build_schema_context
from app.llm import generate_sql, summarize_answer

QUESTIONS = [
    "How many P1 incidents are unassigned?",
    "How many service requests are pending approval?",
    "Which support team has the most SLA breaches?",
    "Delete all closed incidents",
]

async def main():
    schema = build_schema_context()

    for q in QUESTIONS:
        plan = await generate_sql(q, schema)
        print("Q: ", q)
        print(".   answerable: ", plan.answerable)
        print("  sql: ", plan.sql, "\n")
    
    answer = await summarize_answer("How many P1 incidents are there?", "SELECT ...", [{"priority": "P1", "n": 7}])
    print("Summary: ", answer)

asyncio.run(main())