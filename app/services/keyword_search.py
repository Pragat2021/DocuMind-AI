
from rank_bm25 import BM25Okapi
import re


def tokenize(text: str) -> list[str]:
    """Convert text into lowercase words."""
    return re.findall(r"\b\w+\b", text.lower())


def keyword_search(
    query: str,
    documents: list[dict],
    top_k: int = 3
) -> list[dict]:
    """Search document chunks using BM25."""

    if not documents:
        return []

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero")

    tokenized_documents = [
        tokenize(document["text"])
        for document in documents
    ]

    tokenized_query = tokenize(query)

    if not tokenized_query:
        return []

    bm25 = BM25Okapi(tokenized_documents)
    scores = bm25.get_scores(tokenized_query)

    ranked_results = []

    for index, score in enumerate(scores):

        matched_terms = list(
            set(tokenized_query).intersection(
                set(tokenized_documents[index])
            )
        )

        # Include matching documents even if BM25 score is negative
        if matched_terms:
            ranked_results.append({
                **documents[index],
                "bm25_score": float(score),
                "matched_terms": matched_terms
            })

    ranked_results.sort(
        key=lambda item: item["bm25_score"],
        reverse=True
    )

    return ranked_results[:top_k]

