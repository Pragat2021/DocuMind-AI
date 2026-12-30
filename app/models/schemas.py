from pydantic import BaseModel, Field


class SearchRequest(BaseModel):

    query: str = Field(
        min_length=2,
        description="Question to search in documents"
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of relevant chunks to retrieve"
    )

class QuestionRequest(BaseModel):

    question: str = Field(
        min_length=2,
        description="Question about uploaded documents"
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10,
        description="Number of relevant chunks"
    )
