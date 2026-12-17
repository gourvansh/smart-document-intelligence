from pydantic import BaseModel


class ExtractionEntities(BaseModel):
    invoice_number: str | None = None
    invoice_date: str | None = None
    contract_date: str | None = None
    total_amount: str | None = None
    currency: str | None = None
    vendor: str | None = None
    customer: str | None = None
    parties: list[str] = []


class ExtractionResponse(BaseModel):
    document_type: str | None = None
    entities: ExtractionEntities
    confidence: float
    raw_text_snippet: str
