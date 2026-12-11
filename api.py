from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from agent import ask_agent_async, get_agent
from rag import ask


class AskRequest(BaseModel):
    question: str


class SourceItem(BaseModel):
    file_name: str
    score: float | None = None
    text: str


class AskResponse(BaseModel):
    answer: str
    sources: list[SourceItem]


class AgentChatRequest(BaseModel):
    message: str
    session_id: str = "default"


class AgentChatResponse(BaseModel):
    answer: str
    tools_used: list[str]
    sources: list[SourceItem]


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Warm up the RAG engine and agent tools once at startup
    get_agent()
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


@app.post("/agent/chat", response_model=AgentChatResponse)
async def agent_chat(payload: AgentChatRequest):
    try:
        return await ask_agent_async(payload.message, session_id=payload.session_id)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
