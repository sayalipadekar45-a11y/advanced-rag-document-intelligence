
import re


def clean_text(text):
    """
    Clean extra spaces and line breaks.
    """

    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    text = re.sub(r"\s+", " ", text)

    return text.strip()


def create_chunks(
    pages,
    chunk_size=100,
    overlap=20
):
    """
    Create word-based chunks.

    chunk_size = number of words in each chunk
    overlap = number of words shared between chunks
    """

    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool):
        raise ValueError("chunk_size must be an integer.")

    if not isinstance(overlap, int) or isinstance(overlap, bool):
        raise ValueError("overlap must be an integer.")

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "overlap must be non-negative and smaller than chunk_size."
        )

    if not isinstance(pages, list):
        raise TypeError("pages must be a list.")

    chunks = []
    global_chunk_id = 0

    for page_data in pages:

        if not isinstance(page_data, dict):
            raise ValueError("Each page must be a dictionary.")

        if "page" not in page_data or "text" not in page_data:
            raise ValueError(
                "Each page must contain 'page' and 'text' fields."
            )

        page_number = page_data["page"]

        text = clean_text(page_data["text"])

        if not text:
            continue

        words = text.split()
        start = 0

        while start < len(words):

            end = start + chunk_size

            chunk_words = words[start:end]
            chunk_text = " ".join(chunk_words)

            if chunk_text:
                chunks.append({
                    "chunk_id": global_chunk_id,
                    "page": page_number,
                    "text": chunk_text
                })

                global_chunk_id += 1

            if end >= len(words):
                break

            start = end - overlap

    return chunks
