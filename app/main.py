import logging, asyncio
from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from openai import OpenAIError, APITimeoutError
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from app.db import get_async_db
from app.service import answer_question

logger = logging.getLogger(__name__)

app = FastAPI(title="SQLGuard")


class Question(BaseModel):
    question: str = Field(min_length=3, max_length=500)

@app.get("/health", tags=["health"])
def health_check():
    return JSONResponse(
        content= {
            "status": "ok"
        }
    )

@app.get("/readyz")
async def db_redis_health_check(db: AsyncSession = Depends(get_async_db)):
    try:
        await asyncio.wait_for(db.execute(text("SELECT 1")), timeout=2.0)
        return {
            "status": "ok"
        }
    except Exception as e:
        logger.error("Readiness check failed : %s", e)
        raise HTTPException(status_code=503, detail="DB connection failed")


@app.post("/ask")
async def ask(body: Question):
    try:
        return await answer_question(body.question)
    except ValueError as e:
        logger.warning("ask failed: %s", e)
        raise HTTPException(status_code=422, detail="Could not process query for this ask")
    except APITimeoutError as e:
        logger.warning("Response Timed out: %s", e)
        raise HTTPException(status_code=504, detail="AI Service Timed out")
    except OpenAIError as e:
        logger.error("LLM error: %s", e)
        raise HTTPException(status_code=503, detail=f"AI service temporarily unavailable")