from pathlib import Path
from typing import Tuple
import pdfplumber
from PIL import Image
import pytesseract
from pdf2image import convert_from_path
from app.core.config import settings


def _extract_text_pdf(path: Path) -> Tuple[str, bool]:
    text_chunks = []
    with pdfplumber.open(path) as pdf:
        for index, page in enumerate(pdf.pages):
            if index >= settings.max_pages:
                break
            page_text = page.extract_text() or ""
            text_chunks.append(page_text)
    combined = "\n".join(text_chunks).strip()
    return combined, bool(combined)


def _ocr_pdf(path: Path) -> str:
    images = convert_from_path(str(path), fmt="png")
    text_chunks = [
        pytesseract.image_to_string(image, lang=settings.ocr_language)
        for image in images[: settings.max_pages]
    ]
    return "\n".join(text_chunks).strip()


def _ocr_image(path: Path) -> str:
    image = Image.open(path)
    return pytesseract.image_to_string(image, lang=settings.ocr_language).strip()


def extract_text_from_document(path: Path, mime_type: str) -> str:
    if mime_type == "application/pdf":
        text, has_text = _extract_text_pdf(path)
        if has_text:
            return text
        return _ocr_pdf(path)
    if mime_type.startswith("image/"):
        return _ocr_image(path)
    return ""
