# backend/app/pdf_utils.py
from io import BytesIO
from typing import List
import re

# Prefer pdfplumber, fall back to pypdf; optional OCR via pytesseract
try:
    import pdfplumber
    _HAS_PDFPLUMBER = True
except Exception:
    _HAS_PDFPLUMBER = False

try:
    from pypdf import PdfReader
    _HAS_PYPDF = True
except Exception:
    _HAS_PYPDF = False

try:
    from PIL import Image
    import pytesseract
    _HAS_TESSERACT = True
except Exception:
    _HAS_TESSERACT = False

def extract_text_from_bytes(b: bytes) -> str:
    """
    Robust PDF/text extraction:
    - Try pdfplumber (best for text PDFs)
    - Fallback to pypdf PdfReader
    - If both fail and Tesseract is available, attempt OCR page images (via pdfplumber page images)
    - Final fallback: naive decode (keeps backward compatibility)
    """
    text = ""

    # 1) pdfplumber preferred extraction
    if _HAS_PDFPLUMBER:
        try:
            with pdfplumber.open(BytesIO(b)) as pdf:
                pages_text = []
                for p in pdf.pages:
                    t = p.extract_text()
                    if t:
                        pages_text.append(t)
                text = "\n".join(pages_text).strip()
        except Exception:
            text = ""

    # 2) if no text found and pypdf available, try that
    if not text and _HAS_PYPDF:
        try:
            reader = PdfReader(BytesIO(b))
            pages = []
            for pg in reader.pages:
                try:
                    t = pg.extract_text()
                except Exception:
                    t = ""
                pages.append(t or "")
            text = "\n".join(pages).strip()
        except Exception:
            text = ""

    # 3) OCR fallback (only if installed)
    if (not text) and _HAS_TESSERACT and _HAS_PDFPLUMBER:
        try:
            with pdfplumber.open(BytesIO(b)) as pdf:
                pages_text = []
                for p in pdf.pages:
                    try:
                        # p.to_image() returns an object with .original (PIL image)
                        pil_image = p.to_image(resolution=150).original
                        ocr_text = pytesseract.image_to_string(pil_image)
                        pages_text.append(ocr_text)
                    except Exception:
                        pages_text.append("")
                text = "\n".join(pages_text).strip()
        except Exception:
            text = ""

    # 4) final fallback: naive decode
    if not text:
        try:
            text = b.decode('utf-8', errors='ignore')
        except Exception:
            text = ""

    # cleanup whitespace
    text = re.sub(r"\s+", " ", text).strip()
    return text


def chunk_text(text: str, max_chars: int = 2000) -> List[str]:
    """Naive character-based chunking. Replace with tokenizer-based chunking if desired."""
    if not text:
        return []
    chunks = []
    i = 0
    step = max_chars
    while i < len(text):
        chunk = text[i:i+step].strip()
        if chunk:
            chunks.append(chunk)
        i += step
    return chunks
