from sentence_transformers import CrossEncoder


# Load lightweight reranking model
MODEL_NAME = "cross-encoder/ms-marco-MiniLM-L-6-v2"

reranker = CrossEncoder(
    MODEL_NAME,
    device="cpu"
)


def rerank_documents(
    query: str,
    documents: list[dict],
    top_k: int = 3
) -> list[dict]:
    """
    Rerank retrieved documents based on query relevance.
    """

    if not documents:
        return []

    pairs = [
        (query, document["text"])
        for document in documents
    ]

    scores = reranker.predict(pairs)

    ranked_results = []

    for document, score in zip(documents, scores):

        ranked_results.append({
            **document,
            "rerank_score": float(score)
        })

    ranked_results.sort(
        key=lambda item: item["rerank_score"],
        reverse=True
    )

    return ranked_results[:top_k]
