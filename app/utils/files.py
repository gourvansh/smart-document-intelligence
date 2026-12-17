import mimetypes
import tempfile
from pathlib import Path
from fastapi import UploadFile


def persist_upload(upload: UploadFile) -> Path:
    suffix = Path(upload.filename or "document").suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(upload.file.read())
        return Path(tmp.name)


def detect_mime_type(path: Path) -> str:
    mime_type, _ = mimetypes.guess_type(path)
    return mime_type or "application/octet-stream"
