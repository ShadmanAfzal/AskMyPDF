from fastapi import FastAPI, Depends
from fastapi.responses import StreamingResponse
from server.dependencies import get_chroma_client
from .croma_client import ChromaClient
from pydantic import BaseModel
from .llm import stream_answer

app = FastAPI(
    title="PDF RAG System",
    description="A PDF RAG system built with FastAPI and ChromaDB",
    version="0.0.1",
)

class AskRequest(BaseModel):
    question: str
    top_k: int = 5

@app.get("/health")
def read_root():
    return {"status": "ok"}

@app.post("/ask")
def ask(
    request: AskRequest,
    chroma: ChromaClient = Depends(get_chroma_client)
):
    results = chroma.search(request.question, request.top_k)
    context = chroma.build_context(results)
    generator = stream_answer(request.question, context)

    return StreamingResponse(generator, media_type="text/plain")
