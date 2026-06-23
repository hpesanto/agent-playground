from datetime import datetime

from pydantic import BaseModel

from app.models.csv_file import CsvFile
from app.models.parameter import Parameter


class AgentCreate(BaseModel):
    name: str
    description: str | None = None
    file_path: str


class AgentUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    file_path: str | None = None


class Agent(BaseModel):
    id: str
    name: str
    description: str | None = None
    file_path: str
    source_code: str
    entrypoint: str
    parameters: list[Parameter]
    csv_file: CsvFile | None = None
    created_at: datetime
    updated_at: datetime


class AgentSummary(BaseModel):
    id: str
    name: str
    description: str | None = None
    entrypoint: str
    parameter_count: int
    has_csv: bool
    created_at: datetime
