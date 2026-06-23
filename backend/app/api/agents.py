import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException

from app.core.file_reader import FileReadError, read_agent_file
from app.core.parser import ParsingError, parse_agent_code
from app.models.agent import Agent, AgentCreate, AgentSummary, AgentUpdate
from app.storage.local import LocalStorage

router = APIRouter()
storage = LocalStorage()


@router.post("/agents", response_model=Agent, status_code=201)
def create_agent(data: AgentCreate):
    try:
        source_code = read_agent_file(data.file_path)
    except FileReadError as e:
        raise HTTPException(status_code=400, detail=e.message)

    try:
        result = parse_agent_code(source_code)
    except ParsingError as e:
        error_detail = {"detail": e.message, "errors": [{"type": "parsing_error", "message": e.message, "line": e.line}]}
        raise HTTPException(status_code=400, detail=e.message)

    now = datetime.now(timezone.utc)
    agent = Agent(
        id=str(uuid.uuid4()),
        name=data.name,
        description=data.description,
        file_path=data.file_path,
        source_code=source_code,
        entrypoint=result.entrypoint,
        parameters=result.parameters,
        created_at=now,
        updated_at=now,
    )
    storage.save_agent(agent)
    return agent


@router.get("/agents", response_model=list[AgentSummary])
def list_agents():
    agents = storage.list_agents()
    return [
        AgentSummary(
            id=a.id,
            name=a.name,
            description=a.description,
            entrypoint=a.entrypoint,
            parameter_count=len(a.parameters),
            has_csv=a.csv_file is not None,
            created_at=a.created_at,
        )
        for a in agents
    ]


@router.get("/agents/{agent_id}", response_model=Agent)
def get_agent(agent_id: str):
    agent = storage.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agente nao encontrado")
    return agent


@router.patch("/agents/{agent_id}", response_model=Agent)
def update_agent(agent_id: str, data: AgentUpdate):
    agent = storage.get_agent(agent_id)
    if not agent:
        raise HTTPException(status_code=404, detail="Agente nao encontrado")

    if data.name is not None:
        agent.name = data.name
    if data.description is not None:
        agent.description = data.description

    if data.file_path is not None:
        try:
            source_code = read_agent_file(data.file_path)
        except FileReadError as e:
            raise HTTPException(status_code=400, detail=e.message)
        try:
            result = parse_agent_code(source_code)
        except ParsingError as e:
            raise HTTPException(status_code=400, detail=e.message)

        agent.file_path = data.file_path
        agent.source_code = source_code
        agent.entrypoint = result.entrypoint
        agent.parameters = result.parameters

        if agent.csv_file:
            from app.core.csv_validator import validate_csv_columns
            param_names = [p.name for p in agent.parameters]
            if set(agent.csv_file.columns) != set(param_names):
                agent.csv_file.validation_status = "invalid"
                agent.csv_file.validation_errors = [
                    f"Colunas do CSV nao correspondem aos novos parametros. "
                    f"Esperado: {param_names}, Encontrado: {agent.csv_file.columns}"
                ]

    agent.updated_at = datetime.now(timezone.utc)
    storage.save_agent(agent)
    return agent


@router.delete("/agents/{agent_id}", status_code=204)
def delete_agent(agent_id: str):
    if not storage.delete_agent(agent_id):
        raise HTTPException(status_code=404, detail="Agente nao encontrado")
