import argparse
import json
import sys

from app.core.executor import execute_agent, get_row_values, ExecutionError
from app.core.file_reader import read_agent_file, FileReadError
from app.core.parser import parse_agent_code, ParsingError
from app.core.csv_validator import validate_csv, CsvValidationError
from app.storage.local import LocalStorage
from app.models.agent import Agent
from datetime import datetime, timezone
import uuid

storage = LocalStorage()


def cmd_list_agents(args):
    agents = storage.list_agents()
    result = [
        {
            "id": a.id,
            "name": a.name,
            "entrypoint": a.entrypoint,
            "parameter_count": len(a.parameters),
            "has_csv": a.csv_file is not None,
        }
        for a in agents
    ]
    print(json.dumps(result, indent=2))


def cmd_register(args):
    try:
        source = read_agent_file(args.file)
    except FileReadError as e:
        print(json.dumps({"error": e.message}), file=sys.stderr)
        sys.exit(1)

    try:
        result = parse_agent_code(source)
    except ParsingError as e:
        print(json.dumps({"error": e.message, "line": e.line}), file=sys.stderr)
        sys.exit(1)

    now = datetime.now(timezone.utc)
    agent = Agent(
        id=str(uuid.uuid4()),
        name=args.name,
        file_path=args.file,
        source_code=source,
        entrypoint=result.entrypoint,
        parameters=result.parameters,
        created_at=now,
        updated_at=now,
    )
    storage.save_agent(agent)
    print(json.dumps(agent.model_dump(), indent=2, default=str))


def cmd_validate_csv(args):
    agent = storage.get_agent(args.agent_id)
    if not agent:
        print(json.dumps({"error": "Agente nao encontrado"}), file=sys.stderr)
        sys.exit(1)

    try:
        result = validate_csv(args.file, agent.parameters)
    except CsvValidationError as e:
        print(json.dumps({"error": e.message}), file=sys.stderr)
        sys.exit(1)

    print(json.dumps({
        "validation_status": result.validation_status,
        "row_count": result.row_count,
        "columns": result.columns,
        "validation_errors": result.validation_errors,
    }, indent=2))


def cmd_execute(args):
    agent = storage.get_agent(args.agent_id)
    if not agent:
        print(json.dumps({"error": "Agente nao encontrado"}), file=sys.stderr)
        sys.exit(1)

    csv_path = storage.get_csv_path(args.agent_id)
    if not csv_path:
        print(json.dumps({"error": "Nenhum CSV vinculado"}), file=sys.stderr)
        sys.exit(1)

    try:
        values = get_row_values(str(csv_path), args.row, agent.parameters)
    except ExecutionError as e:
        print(json.dumps({"error": e.message}), file=sys.stderr)
        sys.exit(1)

    execution = execute_agent(
        agent_id=agent.id,
        source_code=agent.source_code,
        entrypoint=agent.entrypoint,
        input_values=values,
        csv_row=args.row,
    )
    storage.save_execution(execution)
    print(json.dumps(execution.model_dump(), indent=2, default=str))


def cmd_history(args):
    executions, total = storage.list_executions(args.agent_id)
    result = {
        "total": total,
        "items": [e.model_dump() for e in executions],
    }
    print(json.dumps(result, indent=2, default=str))


def main():
    parser = argparse.ArgumentParser(prog="agent-playground", description="Agent Playground CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list-agents", help="Listar agentes cadastrados")

    reg = sub.add_parser("register", help="Cadastrar novo agente")
    reg.add_argument("--name", required=True, help="Nome do agente")
    reg.add_argument("--file", required=True, help="Caminho do arquivo .py")

    val = sub.add_parser("validate-csv", help="Validar CSV para um agente")
    val.add_argument("--agent-id", required=True, help="ID do agente")
    val.add_argument("--file", required=True, help="Caminho do CSV")

    exe = sub.add_parser("execute", help="Executar agente com linha do CSV")
    exe.add_argument("--agent-id", required=True, help="ID do agente")
    exe.add_argument("--row", type=int, required=True, help="Numero da linha")

    hist = sub.add_parser("history", help="Historico de execucoes")
    hist.add_argument("--agent-id", required=True, help="ID do agente")

    args = parser.parse_args()

    commands = {
        "list-agents": cmd_list_agents,
        "register": cmd_register,
        "validate-csv": cmd_validate_csv,
        "execute": cmd_execute,
        "history": cmd_history,
    }
    commands[args.command](args)


if __name__ == "__main__":
    main()
