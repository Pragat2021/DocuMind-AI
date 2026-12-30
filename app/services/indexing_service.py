from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import chunk_document
from app.services.embedding_service import generate_embeddings
from app.services.vector_store import store_embeddings


def index_document(file_path: str):

    # Step 1: Extract PDF text
    extracted_data = extract_text_from_pdf(file_path)

    # Step 2: Generate text chunks
    chunked_data = chunk_document(extracted_data)

    chunks = chunked_data["chunks"]

    if not chunks:
        raise ValueError("No text found in PDF")

    # Step 3: Generate embeddings
    texts = [chunk["text"] for chunk in chunks]
    embeddings = generate_embeddings(texts)

    # Step 4: Add filename to chunk metadata
    for chunk in chunks:
        chunk["filename"] = chunked_data["filename"]

    # Step 5: Store in ChromaDB
    stored_count = store_embeddings(chunks, embeddings)

    return {
        "filename": chunked_data["filename"],
        "total_chunks": len(chunks),
        "stored_chunks": stored_count,
        "status": "indexed"
    }
