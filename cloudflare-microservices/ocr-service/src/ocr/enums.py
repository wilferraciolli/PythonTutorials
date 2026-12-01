from enum import Enum


class OcrProvider(str, Enum):
    """
    - GROQ: a vision LLM (Llama 4 Scout). Fast, generous free tier. Images only.
    - GEMINI: reads images and whole PDFs natively, page by page.
    - OCRSPACE: classic OCR engine. Free tier: small files, PDFs up to 3 pages.
    """
    GROQ = "GROQ"
    GEMINI = "GEMINI"
    OCRSPACE = "OCRSPACE"
