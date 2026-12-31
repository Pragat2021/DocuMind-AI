from fastapi import FastAPI

from app.database import Base, engine
from app.models.user import User
from app.api.documents import router as documents_router
from app.api.auth import router as auth_router


app = FastAPI(
    title="KnowledgeHub AI",
    description="Hybrid RAG Document Intelligence API",
    version="0.2.0"
)


# Create database tables
Base.metadata.create_all(bind=engine)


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


# Existing document APIs
app.include_router(
    documents_router,
    prefix="/documents",
    tags=["Documents"]
)


# Authentication APIs
app.include_router(
    auth_router,
    prefix="/auth",
    tags=["Authentication"]
)
