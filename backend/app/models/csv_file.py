from datetime import datetime
from enum import Enum

from pydantic import BaseModel


class ValidationStatus(str, Enum):
    VALID = "valid"
    INVALID = "invalid"
    PENDING = "pending"


class CsvFile(BaseModel):
    filename: str
    stored_path: str
    size_bytes: int
    row_count: int
    columns: list[str]
    validation_status: ValidationStatus = ValidationStatus.PENDING
    validation_errors: list[str] = []
    uploaded_at: datetime
