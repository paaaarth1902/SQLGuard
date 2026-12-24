import logging
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from openai import OpenAIError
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

@app.post("/ask")
async def ask(body: Question):
    try:
        return await answer_question(body.question)
    except ValueError as e:
        logger.warning("ask failed: %s", e)
        raise HTTPException(status_code=422, detail="Could not process query for this ask")
    except OpenAIError as e:
        raise HTTPException(status_code=503, detail=f"LLM problem: {e}")