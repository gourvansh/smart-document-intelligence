from __future__ import annotations
import json
import re
from typing import Protocol
from openai import OpenAI
from app.core.config import settings


class LLMClient(Protocol):
    def extract_entities(self, prompt: str) -> dict:
        ...


class OpenAIClient:
    def __init__(self, api_key: str) -> None:
        self.client = OpenAI(api_key=api_key)

    def extract_entities(self, prompt: str) -> dict:
        response = self.client.responses.create(
            model="gpt-4.1-mini",
            input=prompt,
            temperature=0.1,
        )
        content = response.output_text
        return _safe_json_parse(content)


class MockLLMClient:
    def extract_entities(self, prompt: str) -> dict:
        amount = re.search(r"\b(\d{2,6}\.\d{2})\b", prompt)
        date = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", prompt)
        return {
            "document_type": None,
            "entities": {
                "invoice_number": None,
                "invoice_date": date.group(1) if date else None,
                "contract_date": None,
                "total_amount": amount.group(1) if amount else None,
                "currency": "USD" if amount else None,
                "vendor": None,
                "customer": None,
                "parties": [],
            },
            "confidence": 0.55,
        }


def _safe_json_parse(content: str) -> dict:
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise


def get_llm_client() -> LLMClient:
    if settings.llm_provider == "mock" or not settings.openai_api_key:
        return MockLLMClient()
    return OpenAIClient(settings.openai_api_key)
