import pymupdf
from pathlib import Path


def extract_text_from_pdf(file_path: str) -> dict:
    """
    Extract text from every page of a PDF.
    """

    pdf_path = Path(file_path)

    if not pdf_path.exists():
        raise FileNotFoundError("PDF file not found")

    extracted_pages = []

    with pymupdf.open(pdf_path) as document:

        for page_number, page in enumerate(document, start=1):

            text = page.get_text().strip()

            extracted_pages.append({
                "page": page_number,
                "text": text
            })

    return {
        "filename": pdf_path.name,
        "total_pages": len(extracted_pages),
        "pages": extracted_pages
    }
