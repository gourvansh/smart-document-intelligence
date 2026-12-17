# Smart Document Intelligence

A document intelligence service that extracts structured fields from invoices and contracts. It accepts PDF and image uploads, reads text with pdfplumber, falls back to Tesseract OCR for scanned pages and images, and asks an LLM to return the fields as JSON that follows a fixed schema. The result is served through a FastAPI endpoint.

Without an OpenAI API key the service still runs end to end: a mock extractor fills in the date and amount it can find with simple patterns, so the API can be tried and tested offline.

## Architecture

```mermaid
flowchart LR
    U[Client upload<br/>PDF or image] --> API[FastAPI<br/>POST /v1/extract]
    API --> TMP[Temp file storage]
    TMP --> TYPE{File type}
    TYPE -- PDF --> PL[pdfplumber<br/>text layer]
    PL -- no text --> OCR1[pdf2image + Tesseract OCR]
    TYPE -- image --> OCR2[Tesseract OCR]
    PL -- text found --> PROMPT[Prompt with JSON schema]
    OCR1 --> PROMPT
    OCR2 --> PROMPT
    PROMPT --> KEY{OpenAI key set<br/>and provider not mock?}
    KEY -- yes --> LLM[OpenAI Responses API<br/>gpt-4.1-mini]
    KEY -- no --> MOCK[Mock extractor<br/>regex date and amount]
    LLM --> PARSE[Safe JSON parse]
    MOCK --> RESP
    PARSE --> RESP[ExtractionResponse<br/>entities, confidence, text snippet]
```

## Features

- Upload endpoint `POST /v1/extract` for PDFs and images, with an optional `doc_type` form field (`invoice` or `contract`).
- Text extraction with pdfplumber for digital PDFs, and Tesseract OCR (through pdf2image and poppler) for scanned PDFs and images.
- Page limit per document (`DOC_INTEL_MAX_PAGES`, default 5).
- LLM extraction with a strict JSON schema: invoice number, invoice date, contract date, total amount, currency, vendor, customer and parties.
- Tolerant JSON parsing that recovers a JSON object embedded in extra text.
- Mock extractor when no API key is configured or `DOC_INTEL_LLM_PROVIDER=mock`.
- Structured JSON logging and a Dockerfile that installs Tesseract and poppler.

## Project structure

```text
app/
  main.py             FastAPI app
  api/routes.py       POST /v1/extract
  core/               Settings (DOC_INTEL_ prefix) and JSON logging
  pipeline/           Runs text extraction, then entity extraction
  schemas.py          Response models
  services/
    ocr.py            pdfplumber and Tesseract text extraction
    extraction.py     Extraction prompt and schema
    llm.py            OpenAI client, mock client, JSON parsing
  utils/files.py      Upload storage and MIME detection
tests/                Offline smoke tests
Dockerfile
```

## Setup

```bash
git clone https://github.com/gourvansh/smart-document-intelligence.git
cd smart-document-intelligence
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For OCR, install Tesseract and poppler on the host (the Docker image installs both):

```bash
# macOS
brew install tesseract poppler
# Debian / Ubuntu
sudo apt-get install tesseract-ocr poppler-utils
```

Optional API key:

```bash
cp .env.example .env   # add your key, or leave it empty to use the mock extractor
```

| Variable | Default | Purpose |
| --- | --- | --- |
| `DOC_INTEL_OPENAI_API_KEY` | empty | OpenAI key. When empty, the mock extractor is used. |
| `DOC_INTEL_LLM_PROVIDER` | `openai` | Set to `mock` to force the offline mock extractor. |
| `DOC_INTEL_OCR_LANGUAGE` | `eng` | Tesseract language code. |
| `DOC_INTEL_MAX_PAGES` | `5` | Maximum pages read per document. |

## Usage

```bash
uvicorn app.main:app --reload
```

```bash
curl -X POST http://localhost:8000/v1/extract \
  -F "file=@invoice.pdf" \
  -F "doc_type=invoice"
```

Sample response shape:

```json
{
  "document_type": "invoice",
  "entities": {
    "invoice_number": "INV-2024-109",
    "invoice_date": "2024-08-12",
    "contract_date": null,
    "total_amount": "1490.00",
    "currency": "USD",
    "vendor": "Northwind Services",
    "customer": "Acme Corp",
    "parties": ["Northwind Services", "Acme Corp"]
  },
  "confidence": 0.87,
  "raw_text_snippet": "..."
}
```

The interactive API docs are at http://localhost:8000/docs.

### Docker

```bash
docker build -t smart-document-intelligence .
docker run -p 8000:8000 --env-file .env smart-document-intelligence
```

## Tests

```bash
pip install pytest httpx reportlab
DOC_INTEL_LLM_PROVIDER=mock python -m pytest -q
```

The tests generate a small invoice PDF and check the upload endpoint, the response fields, the prompt and MIME detection. They run offline with the mock extractor. Result on 17 Dec 2026: 4 passed.

## Limitations

- Uploaded files are written to temporary files and are not deleted after processing.
- The mock extractor only fills the date and amount, and returns a fixed confidence of 0.55.
- There is no authentication or upload size limit on the API.

## License

[MIT](LICENSE)
