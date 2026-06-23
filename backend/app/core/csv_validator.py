import csv
from datetime import datetime, timezone
from pathlib import Path

from app.models.csv_file import CsvFile, ValidationStatus
from app.models.parameter import Parameter

MAX_CSV_SIZE = 10 * 1024 * 1024  # 10MB


class CsvValidationError(Exception):
    def __init__(self, message: str, expected: list[str] | None = None, actual: list[str] | None = None):
        self.message = message
        self.expected = expected
        self.actual = actual
        super().__init__(message)


class CsvValidationResult:
    def __init__(
        self,
        filename: str,
        size_bytes: int,
        row_count: int,
        columns: list[str],
        validation_status: str,
        validation_errors: list[str],
        preview: list[dict[str, str]],
    ):
        self.filename = filename
        self.size_bytes = size_bytes
        self.row_count = row_count
        self.columns = columns
        self.validation_status = validation_status
        self.validation_errors = validation_errors
        self.preview = preview


def validate_csv(
    file_path: str,
    parameters: list[Parameter],
) -> CsvValidationResult:
    path = Path(file_path)
    size = path.stat().st_size

    if size > MAX_CSV_SIZE:
        raise CsvValidationError(
            f"Arquivo CSV excede o limite de 10MB ({size / (1024*1024):.1f}MB)"
        )

    try:
        content = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        raise CsvValidationError("Arquivo CSV deve estar em encoding UTF-8")

    if not content.strip():
        raise CsvValidationError("Arquivo CSV vazio")

    reader = csv.DictReader(content.splitlines())
    columns = reader.fieldnames or []

    rows = list(reader)
    preview = rows[:5]
    preview_dicts = [dict(row) for row in preview]

    param_names = {p.name for p in parameters}
    csv_columns = set(columns)
    missing = param_names - csv_columns

    errors: list[str] = []
    status = "valid"

    if missing:
        status = "invalid"
        errors.append(
            f"Colunas faltantes no CSV: {sorted(missing)}. "
            f"Esperado: {sorted(param_names)}"
        )

    return CsvValidationResult(
        filename=path.name,
        size_bytes=size,
        row_count=len(rows),
        columns=list(columns),
        validation_status=status,
        validation_errors=errors,
        preview=preview_dicts,
    )


def validate_csv_columns(columns: list[str], param_names: list[str]) -> bool:
    return set(param_names).issubset(set(columns))
