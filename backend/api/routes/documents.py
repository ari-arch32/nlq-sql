from __future__ import annotations

from pathlib import Path
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile, status
from pydantic import BaseModel

from backend.core.settings import get_settings
from backend.ingestion.errors import IngestionError
from backend.ingestion.models import TableMetadata
from backend.ingestion.service import ExcelIngestionService

router = APIRouter(tags=["documents"])

SUPPORTED_EXTENSIONS = {".xlsx"}


class DocumentUploadResponse(BaseModel):
    job_id: str
    status: str
    message: str
    tables: list[TableMetadata] = []


@router.post("/documents", response_model=DocumentUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_documents(files: list[UploadFile] | None = File(default=None)) -> DocumentUploadResponse:
    if not files:
        raise HTTPException(status_code=400, detail="At least one Excel file is required.")

    unsupported = [file.filename or "unnamed file" for file in files if not _is_supported_excel(file.filename)]
    if unsupported:
        raise HTTPException(status_code=400, detail="Only Excel .xlsx files are supported.")

    settings = get_settings()
    saved_paths: list[Path] = []
    job_id = uuid4().hex
    job_upload_dir = settings.upload_dir / job_id
    job_upload_dir.mkdir(parents=True, exist_ok=True)
    for file in files:
        destination = job_upload_dir / Path(file.filename or "workbook.xlsx").name
        destination.write_bytes(await file.read())
        saved_paths.append(destination)

    try:
        result = ExcelIngestionService(settings.database_path).ingest(saved_paths)
    except IngestionError as exc:
        return DocumentUploadResponse(job_id=job_id, status="failed", message=str(exc), tables=[])

    return DocumentUploadResponse(
        job_id=job_id,
        status=result.status,
        message=result.message,
        tables=result.tables,
    )


def _is_supported_excel(filename: str | None) -> bool:
    return bool(filename) and Path(filename).suffix.lower() in SUPPORTED_EXTENSIONS
