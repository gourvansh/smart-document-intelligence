from fastapi import FastAPI
from app.api.routes import router
from app.core.logging import configure_logging

configure_logging()

app = FastAPI(
    title="Smart Document Intelligence",
    version="1.0.0",
    description="LLM + OCR pipeline for invoices and contracts",
)

app.include_router(router)
