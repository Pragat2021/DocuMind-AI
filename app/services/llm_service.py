
import os

from dotenv import load_dotenv
from google import genai


# Load environment variables
load_dotenv()

# Get Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env file")


# Initialize Gemini client
client = genai.Client(api_key=api_key)


def generate_answer(
    query: str,
    context: str
) -> str:
    """
    Generate an answer using retrieved document context.
    """

    prompt = f"""
You are KnowledgeHub AI, a document question-answering assistant.

Answer the user's question using ONLY the provided document context.

If the answer is not available in the context, clearly say:
"The uploaded documents do not contain this information."

Do not invent information.

DOCUMENT CONTEXT:
{context}

USER QUESTION:
{query}

Provide a clear and helpful answer.
"""

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text or "Unable to generate an answer."
