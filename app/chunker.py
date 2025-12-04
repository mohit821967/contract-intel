# app/chunker.py

import uuid

def chunk_text(pages, max_chars=800):
    """
    Very simple chunker:
    - Input: pages = list of page texts
    - Output: list of chunk dicts:
        { id, page_number, char_start, char_end, text }
    """
    chunks = []
    global_char_offset = 0

    for page_number, page_text in enumerate(pages, start=1):
        start = 0

        while start < len(page_text):
            end = min(start + max_chars, len(page_text))
            chunk_text = page_text[start:end]

            chunks.append({
                "id": str(uuid.uuid4()),
                "page_number": page_number,
                "char_start": global_char_offset + start,
                "char_end": global_char_offset + end,
                "text": chunk_text
            })

            start = end

        global_char_offset += len(page_text)

    return chunks
