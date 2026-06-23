from datetime import datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel


class ExecutionStatus(str, Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    ERROR = "error"
    TIMEOUT = "timeout"


class Execution(BaseModel):
    id: str
    agent_id: str
    csv_row: int
    input_values: dict[str, Any]
    status: ExecutionStatus = ExecutionStatus.PENDING
    stdout: str | None = None
    stderr: str | None = None
    exit_code: int | None = None
    return_value: Any = None
    duration_ms: int | None = None
    started_at: datetime
    completed_at: datetime | None = None


class ExecuteRequest(BaseModel):
    row: int


class ExecutionSummary(BaseModel):
    id: str
    csv_row: int
    status: ExecutionStatus
    duration_ms: int | None = None
    started_at: datetime


class ExecutionListResponse(BaseModel):
    items: list[ExecutionSummary]
    total: int
    limit: int
    offset: int
