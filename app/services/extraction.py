import json
from app.services.llm import get_llm_client


EXTRACTION_SCHEMA = {
    "document_type": "invoice|contract",
    "entities": {
        "invoice_number": "string",
        "invoice_date": "YYYY-MM-DD",
        "contract_date": "YYYY-MM-DD",
        "total_amount": "string",
        "currency": "string",
        "vendor": "string",
        "customer": "string",
        "parties": ["string"],
    },
    "confidence": "float (0-1)",
}


def build_prompt(text: str, doc_type: str | None) -> str:
    type_hint = f"Document type: {doc_type}" if doc_type else "Document type: unknown"
    return (
        "You are an expert document extraction system. "
        "Return ONLY valid JSON that matches this schema.\n"
        f"Schema: {json.dumps(EXTRACTION_SCHEMA)}\n"
        f"{type_hint}\n"
        "Document text:\n"
        f"{text}\n"
    )


def extract_entities(text: str, doc_type: str | None) -> dict:
    client = get_llm_client()
    prompt = build_prompt(text, doc_type)
    return client.extract_entities(prompt)
