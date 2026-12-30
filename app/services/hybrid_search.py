
from app.services.embedding_service import generate_embeddings
from app.services.vector_store import search_embeddings, collection
from app.services.keyword_search import keyword_search
from app.services.reranking_service import rerank_documents


def hybrid_search(
    query: str,
    top_k: int = 3
) -> list[dict]:
    """
    Combine semantic search and BM25 keyword search
    using Reciprocal Rank Fusion (RRF),
    then rerank results using a Cross-Encoder.
    """

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    # Step 1: Check whether documents exist
    if collection.count() == 0:
        return []

    # Step 2: Semantic Search
    query_embedding = generate_embeddings([query])[0]

    semantic_results = search_embeddings(
        query_embedding,
        top_k=10
    )

    semantic_documents = []

    for index, text in enumerate(
        semantic_results["documents"][0]
    ):
        metadata = semantic_results["metadatas"][0][index]

        semantic_documents.append({
            "text": text,
            "filename": metadata["filename"],
            "page": metadata["page"]
        })

    # Step 3: BM25 Keyword Search
    stored_data = collection.get(
        include=["documents", "metadatas"]
    )

    all_documents = []

    for text, metadata in zip(
        stored_data["documents"],
        stored_data["metadatas"]
    ):
        all_documents.append({
            "text": text,
            "filename": metadata["filename"],
            "page": metadata["page"]
        })

    keyword_results = keyword_search(
        query=query,
        documents=all_documents,
        top_k=10
    )

    # Step 4: Reciprocal Rank Fusion (RRF)
    fused_scores = {}
    document_lookup = {}

    rrf_k = 60

    search_groups = [
        semantic_documents,
        keyword_results
    ]

    for search_results in search_groups:

        for rank, document in enumerate(
            search_results,
            start=1
        ):
            doc_id = (
                document["filename"],
                document["page"],
                document["text"]
            )

            fused_scores[doc_id] = (
                fused_scores.get(doc_id, 0)
                + 1 / (rrf_k + rank)
            )

            document_lookup[doc_id] = document

    # Step 5: Sort combined search results
    ranked_results = []

    for doc_id, score in sorted(
        fused_scores.items(),
        key=lambda item: item[1],
        reverse=True
    ):
        ranked_results.append({
            **document_lookup[doc_id],
            "hybrid_score": score
        })

    # Step 6: Cross-Encoder Reranking
    final_results = rerank_documents(
        query=query,
        documents=ranked_results,
        top_k=top_k
    )

    return final_results
