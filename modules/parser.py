"""Resume parsing: pdfplumber (PyPDF2 as fallback), python-docx and plain text."""
import io

import pdfplumber
from docx import Document
from PyPDF2 import PdfReader


def _pdf_text(data):
    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            text = "\n".join(page.extract_text() or "" for page in pdf.pages)
        if text.strip():
            return text
    except Exception:
        pass  # try the second library
    return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)


def _docx_text(data):
    document = Document(io.BytesIO(data))
    lines = [p.text for p in document.paragraphs]
    for table in document.tables:
        for row in table.rows:
            lines.extend(cell.text for cell in row.cells)
    return "\n".join(lines)


def extract_text(filename, data):
    extension = filename.rsplit(".", 1)[-1].lower()
    readers = {"pdf": _pdf_text, "docx": _docx_text,
               "txt": lambda d: d.decode("utf-8", errors="ignore")}
    if extension not in readers:
        raise ValueError("Only PDF, DOCX and TXT files are supported.")
    try:
        text = readers[extension](data)
    except Exception as error:
        raise ValueError("Could not read this file. Is it damaged or password protected?") from error
    if len(text.strip()) < 50:
        raise ValueError("Very little text found. Scanned image resumes are not supported.")
    return text
