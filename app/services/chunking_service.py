
def chunk_document(
    extracted_data: dict,
    chunk_size: int = 500,
    overlap: int = 100
) -> dict:

    if chunk_size <= 0:
        raise ValueError("Chunk size must be greater than zero")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size")

    chunks = []
    chunk_id = 1

    for page_data in extracted_data["pages"]:

        text = page_data["text"].strip()
        page_number = page_data["page"]

        if not text:
            continue

        start = 0

        while start < len(text):

            end = min(start + chunk_size, len(text))

            # Avoid breaking words unnecessarily
            if end < len(text):
                last_space = text.rfind(" ", start, end)

                if last_space > start:
                    end = last_space

            chunk_text = text[start:end].strip()

            if chunk_text:
                chunks.append({
                    "chunk_id": chunk_id,
                    "page": page_number,
                    "text": chunk_text
                })

                chunk_id += 1

            if end >= len(text):
                break

            start = max(start + 1, end - overlap)

    return {
        "filename": extracted_data["filename"],
        "total_pages": extracted_data["total_pages"],
        "total_chunks": len(chunks),
        "chunks": chunks
    }
