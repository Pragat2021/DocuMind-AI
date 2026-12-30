from fastapi import FastAPI
from app.api.documents import router as documents_router

app = FastAPI(
    title="KnowledgeHub AI",
    description="Hybrid RAG Document Intelligence API",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "project": "KnowledgeHub AI",
        "message": "Hybrid RAG API is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy"
    }


app.include_router(
    documents_router,
    prefix="/documents",
    tags=["Documents"]
)
