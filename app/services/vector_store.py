
import chromadb
import os
from pathlib import Path


# Persistent database directory
DB_DIR = Path(os.getenv("CHROMA_DB_DIR", "data/chroma_db"))
DB_DIR.mkdir(parents=True, exist_ok=True)


# Initialize ChromaDB client
client = chromadb.PersistentClient(
    path=str(DB_DIR)
)


# Create or get document collection
collection = client.get_or_create_collection(
    name="knowledgehub_documents",
    metadata={"hnsw:space": "cosine"}
)


def store_embeddings(
    chunks: list[dict],
    embeddings
) -> int:
    """
    Store document chunks and their embeddings in ChromaDB.
    """

    if not chunks:
        return 0

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match"
        )

    collection.upsert(
        ids=[
            f"{chunk['filename']}_{chunk['chunk_id']}"
            for chunk in chunks
        ],
        documents=[
            chunk["text"]
            for chunk in chunks
        ],
        embeddings=embeddings.tolist(),
        metadatas=[
            {
                "filename": chunk["filename"],
                "page": chunk["page"],
                "chunk_id": chunk["chunk_id"]
            }
            for chunk in chunks
        ]
    )

    return len(chunks)


def search_embeddings(
    query_embedding,
    top_k: int = 3
) -> dict:
    """
    Search for the most relevant document chunks.
    """

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    total_records = collection.count()

    if total_records == 0:
        return {
            "documents": [],
            "metadatas": [],
            "distances": []
        }

    results = collection.query(
        query_embeddings=[
            query_embedding.tolist()
        ],
        n_results=min(top_k, total_records)
    )

    return results

