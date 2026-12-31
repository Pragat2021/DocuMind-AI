
from pathlib import Path
import os

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.services.pdf_service import extract_text_from_pdf
from app.services.chunking_service import chunk_document
from app.services.indexing_service import index_document
from app.models.schemas import SearchRequest
from app.services.embedding_service import generate_embeddings
from app.services.vector_store import search_embeddings
from app.services.keyword_search import keyword_search
from app.services.vector_store import collection
from app.services.hybrid_search import hybrid_search
from app.models.schemas import QuestionRequest
from app.services.llm_service import generate_answer
from app.models.schemas import SearchRequest, QuestionRequest



router = APIRouter()

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "data/uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# 1. Upload PDF
@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    filename = Path(file.filename).name
    file_path = UPLOAD_DIR / filename

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded PDF is empty"
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    file_path.write_bytes(content)

    return {
        "message": "PDF uploaded successfully",
        "filename": filename,
        "size": len(content)
    }


# 2. Extract PDF Text
@router.get("/extract/{filename}")
def extract_document(filename: str):

    if Path(filename).name != filename or not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF filename"
        )

    file_path = UPLOAD_DIR / filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="PDF file not found"
        )

    try:
        return extract_text_from_pdf(str(file_path))

    except Exception:
        raise HTTPException(
            status_code=422,
            detail="Unable to read PDF"
        )


# 3. Generate Text Chunks
@router.get("/chunk/{filename}")
def chunk_document_api(filename: str):

    if Path(filename).name != filename or not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF filename"
        )

    file_path = UPLOAD_DIR / filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="PDF file not found"
        )

    try:
        extracted_data = extract_text_from_pdf(str(file_path))

        chunked_data = chunk_document(
            extracted_data,
            chunk_size=500,
            overlap=100
        )

        return chunked_data

    except Exception:
        raise HTTPException(
            status_code=422,
            detail="Unable to process PDF into chunks"
        )
# 4. Index PDF into Vector Database
@router.post("/index/{filename}")
def index_pdf(filename: str):

    if Path(filename).name != filename or not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF filename"
        )

    file_path = UPLOAD_DIR / filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="PDF file not found"
        )

    try:
        result = index_document(str(file_path))
        return result

    except Exception as error:
        raise HTTPException(
            status_code=422,
            detail=f"Indexing failed: {str(error)}"
        )

# 5. Semantic Search API
@router.post("/search")
def semantic_search(request: SearchRequest):

    try:
        # Step 1: Generate query embedding
        query_embedding = generate_embeddings(
            [request.query]
        )[0]

        # Step 2: Search relevant chunks
        results = search_embeddings(
            query_embedding,
            request.top_k
        )

        # Step 3: Format search results
        matches = []

        for i in range(len(results["documents"][0])):

            matches.append({
                "text": results["documents"][0][i],
                "filename": results["metadatas"][0][i]["filename"],
                "page": results["metadatas"][0][i]["page"],
                "distance": results["distances"][0][i]
            })

        return {
            "query": request.query,
            "total_results": len(matches),
            "results": matches
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Search failed: {str(error)}"
        )

# 6. BM25 Keyword Search API
@router.post("/keyword-search")
def keyword_search_api(request: SearchRequest):

    try:
        # Step 1: Get stored documents from ChromaDB
        stored_data = collection.get(
            include=["documents", "metadatas"]
        )

        documents = []

        for text, metadata in zip(
            stored_data["documents"],
            stored_data["metadatas"]
        ):
            documents.append({
                "text": text,
                "filename": metadata["filename"],
                "page": metadata["page"]
            })

        # Step 2: Perform BM25 search
        results = keyword_search(
            request.query,
            documents,
            request.top_k
        )

        return {
            "query": request.query,
            "total_results": len(results),
            "results": results
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Keyword search failed: {str(error)}"
        )

# 7. Hybrid Search API
@router.post("/hybrid-search")
def hybrid_search_api(request: SearchRequest):

    try:
        results = hybrid_search(
            query=request.query,
            top_k=request.top_k
        )

        return {
            "query": request.query,
            "total_results": len(results),
            "search_type": "Hybrid Search (Semantic + BM25 + RRF + Cross-Encoder Reranking)",
            "results": results
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Hybrid search failed: {str(error)}"
        )



# 8. AI Question Answering API
@router.post("/ask")
def ask_document_question(request: QuestionRequest):

    try:
        # Step 1: Retrieve relevant document chunks
        results = hybrid_search(
            query=request.question,
            top_k=request.top_k
        )

        if not results:
            return {
                "question": request.question,
                "answer": "No relevant information found in uploaded documents.",
                "sources": []
            }

        # Step 2: Prepare document context
        context_parts = []

        for result in results:
            context_parts.append(
                f"Source: {result['filename']}\n"
                f"Page: {result['page']}\n"
                f"Content: {result['text']}"
            )

        context = "\n\n".join(context_parts)

        # Step 3: Generate answer using Gemini
        answer = generate_answer(
            query=request.question,
            context=context,
            mode=request.mode
        )

        # Step 4: Return answer with sources
        sources = [
            {
                "filename": result["filename"],
                "page": result["page"]
            }
            for result in results
        ]

        return {
            "question": request.question,
            "answer": answer,
            "sources": sources
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Question answering failed: {str(error)}"
        )
