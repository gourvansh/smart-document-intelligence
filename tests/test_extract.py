"""Smoke tests that run offline with the mock LLM (no API key needed)."""
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from reportlab.pdfgen import canvas

from app.main import app
from app.services.extraction import build_prompt
from app.utils.files import detect_mime_type

client = TestClient(app)


@pytest.fixture
def invoice_pdf(tmp_path: Path) -> Path:
    path = tmp_path / "invoice.pdf"
    c = canvas.Canvas(str(path))
    lines = [
        "INVOICE",
        "Invoice Number: INV-2026-0042",
        "Invoice Date: 2026-08-12",
        "Vendor: Northwind Services",
        "Customer: Acme Corp",
        "Total Amount: 1490.00 USD",
    ]
    y = 800
    for line in lines:
        c.drawString(72, y, line)
        y -= 20
    c.save()
    return path


def test_extract_text_pdf(invoice_pdf: Path):
    with invoice_pdf.open("rb") as fh:
        response = client.post(
            "/v1/extract",
            files={"file": ("invoice.pdf", fh, "application/pdf")},
            data={"doc_type": "invoice"},
        )
    assert response.status_code == 200
    body = response.json()
    assert "INV-2026-0042" in body["raw_text_snippet"]
    assert body["entities"]["invoice_date"] == "2026-08-12"
    assert body["entities"]["total_amount"] == "1490.00"


def test_extract_requires_file():
    assert client.post("/v1/extract").status_code == 422


def test_prompt_includes_schema_and_type():
    prompt = build_prompt("Total 10.00", "contract")
    assert "invoice_number" in prompt
    assert "Document type: contract" in prompt
    assert "Total 10.00" in prompt


def test_detect_mime_type():
    assert detect_mime_type(Path("a.pdf")) == "application/pdf"
    assert detect_mime_type(Path("noext")) == "application/octet-stream"
