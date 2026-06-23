import tempfile
from datetime import datetime, timezone
from pathlib import Path

from fastapi import APIRouter, HTTPException, UploadFile

from app.core.csv_validator import CsvValidationError, validate_csv
from app.models.csv_file import CsvFile, ValidationStatus
from app.storage.local import LocalStorage

router = APIRouter()
storage = LocalStorage()


@router.post("/agents/{agent_id}/csv")
async def upload_csv(agent_id: str, csv_file: UploadFile):
    agent = storage.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agente nao encontrado")

    content = await csv_file.read()

    stored_path = storage.save_csv(agent_id, content, csv_file.filename or "data.csv")

    try:
        result = validate_csv(str(stored_path), agent.parameters)
    except CsvValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)

    agent.csv_file = CsvFile(
        filename=csv_file.filename or "data.csv",
        stored_path=str(stored_path),
        size_bytes=result.size_bytes,
        row_count=result.row_count,
        columns=result.columns,
        validation_status=ValidationStatus(result.validation_status),
        validation_errors=result.validation_errors,
        uploaded_at=datetime.now(timezone.utc),
    )
    storage.save_agent(agent)

    return {
        "filename": result.filename,
        "size_bytes": result.size_bytes,
        "row_count": result.row_count,
        "columns": result.columns,
        "validation_status": result.validation_status,
        "validation_errors": result.validation_errors,
        "preview": result.preview,
        "uploaded_at": agent.csv_file.uploaded_at.isoformat(),
    }


@router.get("/agents/{agent_id}/csv/preview")
def get_csv_preview(agent_id: str):
    agent = storage.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agente nao encontrado")

    if not agent.csv_file:
        raise HTTPException(status_code=404, detail="Nenhum CSV vinculado a este agente")

    csv_path = storage.get_csv_path(agent_id)
    if not csv_path:
        raise HTTPException(status_code=404, detail="Arquivo CSV nao encontrado")

    try:
        result = validate_csv(str(csv_path), agent.parameters)
    except CsvValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)

    return {
        "columns": result.columns,
        "rows": result.preview,
        "total_rows": result.row_count,
    }
