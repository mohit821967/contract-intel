# app/pdf_parser.py

import fitz  # PyMuPDF

def parse_pdf(path: str):
    """
    Extract text + pages from a PDF using PyMuPDF.
    Returns:
        full_text (str)
        pages (list[str])
    """
    doc = fitz.open(path)

    pages = []
    full_text = ""

    for page in doc:
        text = page.get_text("text")
        pages.append(text)
        full_text += text + "\n"

    return full_text, pages
