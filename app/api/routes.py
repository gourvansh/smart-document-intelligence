from fastapi import APIRouter, File, UploadFile, Form
from app.pipeline.pipeline import run_pipeline
from app.schemas import ExtractionResponse
from app.utils.files import persist_upload, detect_mime_type

router = APIRouter(prefix="/v1")


@router.post("/extract", response_model=ExtractionResponse)
async def extract_document(
    file: UploadFile = File(...),
    doc_type: str | None = Form(default=None),
) -> ExtractionResponse:
    file_path = persist_upload(file)
    mime_type = detect_mime_type(file_path)
    result = await run_pipeline(file_path, mime_type, doc_type)
    return result
