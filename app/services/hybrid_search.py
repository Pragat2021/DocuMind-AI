from app.services.embedding_service import generate_embeddings
from app.services.vector_store import search_embeddings, collection
from app.services.keyword_search import keyword_search
from app.services.reranking_service import rerank_documents


def hybrid_search(
    query: str,
    top_k: int = 3
) -> list[dict]:

    if not query.strip():
        raise ValueError("Search query cannot be empty")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    if collection.count() == 0:
        return []

    # Step 1: Semantic Search
    query_embedding = generate_embeddings([query])[0]

    semantic_results = search_embeddings(
        query_embedding,
        top_k=20
    )

    semantic_documents = []

    for index, text in enumerate(semantic_results["documents"][0]):
        metadata = semantic_results["metadatas"][0][index]

        semantic_documents.append({
            "text": text,
            "filename": metadata["filename"],
            "page": metadata["page"]
        })

    # Step 2: BM25 Keyword Search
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
        top_k=20
    )

    # Step 3: Reciprocal Rank Fusion
    fused_scores = {}
    document_lookup = {}

    rrf_k = 60

    for search_results in [semantic_documents, keyword_results]:

        for rank, document in enumerate(search_results, start=1):

            doc_id = (
                document["filename"],
                document["text"].strip()
            )

            fused_scores[doc_id] = (
                fused_scores.get(doc_id, 0)
                + 1 / (rrf_k + rank)
            )

            document_lookup[doc_id] = document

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

    # Step 4: Remove exact duplicate chunks
    unique_documents = []
    seen_texts = set()

    for document in ranked_results:

        normalized_text = " ".join(
            document["text"].lower().split()
        )

        if normalized_text not in seen_texts:
            seen_texts.add(normalized_text)
            unique_documents.append(document)

    # Step 5: Cross-Encoder Reranking
    final_results = rerank_documents(
        query=query,
        documents=unique_documents,
        top_k=top_k
    )

    return final_results
