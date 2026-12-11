from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from rag import ask, get_engine


class AskRequest(BaseModel):
    question: str


class SourceItem(BaseModel):
    file_name: str
    score: float | None = None
    text: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceItem]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Warm up the RAG engine once at startup so the first user question is fast
    get_engine()
    yield


app = FastAPI(title="ASTU Study Companion API", lifespan=lifespan)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask_question(payload: AskRequest):
    try:
        return ask(payload.question)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
