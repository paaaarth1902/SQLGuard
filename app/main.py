from fastapi import FastAPI
from fastapi.responses import JSONResponse

app = FastAPI(title="SQLGuard")

@app.get("/health", tags=["health"])
def health_check():
    return JSONResponse(
        content= {
            "status": "ok"
        }
    )