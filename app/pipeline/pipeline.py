from pathlib import Path
from app.schemas import ExtractionResponse, ExtractionEntities
from app.services.ocr import extract_text_from_document
from app.services.extraction import extract_entities


async def run_pipeline(path: Path, mime_type: str, doc_type: str | None) -> ExtractionResponse:
    text = extract_text_from_document(path, mime_type)
    llm_response = extract_entities(text, doc_type)
    entities = ExtractionEntities(**llm_response.get("entities", {}))
    return ExtractionResponse(
        document_type=llm_response.get("document_type", doc_type),
        entities=entities,
        confidence=float(llm_response.get("confidence", 0.5)),
        raw_text_snippet=text[:1000],
    )
