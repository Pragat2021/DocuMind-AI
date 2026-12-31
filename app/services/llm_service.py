import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=api_key)


def generate_answer(
    query: str,
    context: str,
    mode: str = "document"
) -> str:

    if mode == "document":
        instructions = """
You are KnowledgeHub AI, a document intelligence assistant.

1. Answer only using the provided document context.
2. Never invent facts or missing information.
3. Preserve complete sentences and important details.
4. Combine relevant information from multiple chunks.
5. Use headings and bullet points where helpful.
6. If information is unavailable, say:
   The uploaded documents do not contain this information.
7. Mention relevant source filenames and page numbers.
"""

    elif mode == "insights":
        instructions = """
You are KnowledgeHub AI, an intelligent document and learning assistant.

1. Use the uploaded document as the foundation.
2. Supplement with general AI knowledge when useful.
3. Clearly separate:
   - Information from uploaded documents
   - Additional AI insights
4. Never present general knowledge as PDF content.
5. Never invent document details or quotations.
6. Mention document sources and page numbers where applicable.
7. If the PDF lacks the answer, explain this and provide
   relevant additional insights separately.
8. Give clear, detailed and practical explanations.
"""

    else:
        raise ValueError("Invalid answer mode")

    prompt = f"""
{instructions}

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{query}

Generate a helpful and accurate response.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text or "Unable to generate an answer."
