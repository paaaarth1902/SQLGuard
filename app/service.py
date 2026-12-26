from sqlalchemy.exc import DBAPIError
from app.db import build_schema_context, run_readonly_sql
from app.llm import generate_sql, summarize_answer
from app.validator import validate
MAX_TRIES = 2

async def answer_question(ques: str, summarize: bool = True) -> dict:
    schema_context = build_schema_context()
    sql, error = None, None

    for _ in range(MAX_TRIES):
        plan = await generate_sql(ques, schema_context, prev_sql=sql, prev_err=error)

        if not plan.answerable:
            return {
                "question": ques,
                "sql" : None,
                "rows": [],
                "answer": "I cant answer this query from DB"
            }
        sql = plan.sql
        try:
            safe_sql = validate(sql)
            rows = await run_readonly_sql(safe_sql)
            break
        except (ValueError, DBAPIError) as e:
            error = str(getattr(e, "orig", e))
        
    else:
        raise ValueError(f"Could not get a working query. Last error: {error}")
    
    if summarize:
        ans = await summarize_answer(ques, safe_sql, rows)
    else:
        ans = None
    
    return {
        "question": ques,
        "sql": safe_sql,
        "rows": rows,
        "answer": ans
    }