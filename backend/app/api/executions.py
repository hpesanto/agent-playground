from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, Query

from app.core.executor import (
    ExecutionError,
    execute_agent,
    get_row_values,
    is_agent_running,
)
from app.models.execution import (
    ExecuteRequest,
    Execution,
    ExecutionListResponse,
    ExecutionSummary,
)
from app.storage.local import LocalStorage

router = APIRouter()
storage = LocalStorage()


@router.post("/agents/{agent_id}/execute", response_model=Execution, status_code=202)
def trigger_execution(agent_id: str, data: ExecuteRequest):
    agent = storage.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agente nao encontrado")

    if not agent.csv_file or agent.csv_file.validation_status != "valid":
        raise HTTPException(
            status_code=400,
            detail="Nenhum CSV valido vinculado a este agente",
        )

    if is_agent_running(agent_id):
        raise HTTPException(
            status_code=409,
            detail="Uma execucao ja esta em andamento para este agente. Aguarde a conclusao.",
        )

    csv_path = storage.get_csv_path(agent_id)
    if not csv_path:
        raise HTTPException(status_code=400, detail="Arquivo CSV nao encontrado")

    try:
        input_values = get_row_values(str(csv_path), data.row, agent.parameters)
    except ExecutionError as e:
        raise HTTPException(status_code=400, detail=e.message)

    execution = execute_agent(
        agent_id=agent.id,
        source_code=agent.source_code,
        entrypoint=agent.entrypoint,
        input_values=input_values,
        csv_row=data.row,
    )

    storage.save_execution(execution)
    return execution


@router.get("/executions/{execution_id}", response_model=Execution)
def get_execution(execution_id: str):
    execution = storage.get_execution(execution_id)
    if not execution:
        raise HTTPException(status_code=404, detail="Execucao nao encontrada")
    return execution


@router.get("/agents/{agent_id}/executions", response_model=ExecutionListResponse)
def list_executions(
    agent_id: str,
    status: str | None = None,
    limit: int = Query(default=50, le=200),
    offset: int = Query(default=0, ge=0),
):
    agent = storage.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agente nao encontrado")

    executions, total = storage.list_executions(
        agent_id=agent_id,
        status=status,
        limit=limit,
        offset=offset,
    )

    items = [
        ExecutionSummary(
            id=e.id,
            csv_row=e.csv_row,
            status=e.status,
            duration_ms=e.duration_ms,
            started_at=e.started_at,
        )
        for e in executions
    ]

    return ExecutionListResponse(
        items=items,
        total=total,
        limit=limit,
        offset=offset,
    )
