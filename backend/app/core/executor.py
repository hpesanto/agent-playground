import csv
import json
import subprocess
import tempfile
import textwrap
import uuid
from datetime import datetime, timezone
from pathlib import Path

from app.models.execution import Execution, ExecutionStatus
from app.models.parameter import Parameter, ParameterType

SENTINEL = "__AGENT_RETURN__:"
TIMEOUT_SECONDS = 60

_running_agents: set[str] = set()


class ExecutionError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def is_agent_running(agent_id: str) -> bool:
    return agent_id in _running_agents


def _convert_value(value: str, param_type: ParameterType) -> object:
    if param_type == ParameterType.INT:
        return int(value)
    if param_type == ParameterType.FLOAT:
        return float(value)
    if param_type == ParameterType.BOOL:
        return value.lower() in ("true", "1", "yes")
    return value


def get_row_values(
    csv_path: str, row_number: int, parameters: list[Parameter]
) -> dict:
    path = Path(csv_path)
    content = path.read_text(encoding="utf-8")
    reader = csv.DictReader(content.splitlines())
    rows = list(reader)

    if row_number < 1 or row_number > len(rows):
        raise ExecutionError(
            f"Linha {row_number} fora do intervalo. O CSV possui {len(rows)} linhas (1-{len(rows)})."
        )

    row = rows[row_number - 1]
    values = {}
    for param in parameters:
        raw = row.get(param.name, "")
        values[param.name] = _convert_value(raw, param.type)

    return values


def execute_agent(
    agent_id: str,
    source_code: str,
    entrypoint: str,
    input_values: dict,
    csv_row: int,
) -> Execution:
    execution_id = str(uuid.uuid4())
    started_at = datetime.now(timezone.utc)

    execution = Execution(
        id=execution_id,
        agent_id=agent_id,
        csv_row=csv_row,
        input_values=input_values,
        status=ExecutionStatus.RUNNING,
        started_at=started_at,
    )

    _running_agents.add(agent_id)

    try:
        with tempfile.TemporaryDirectory() as tmpdir:
            agent_file = Path(tmpdir) / "agent_module.py"
            agent_file.write_text(source_code, encoding="utf-8")

            args_json = json.dumps(input_values)
            runner_code = textwrap.dedent(f"""\
                import sys
                import json
                sys.path.insert(0, {repr(tmpdir)})
                from agent_module import {entrypoint}
                args = json.loads({repr(args_json)})
                result = {entrypoint}(**args)
                print("{SENTINEL}" + json.dumps(result, default=str))
            """)

            runner_file = Path(tmpdir) / "runner.py"
            runner_file.write_text(runner_code, encoding="utf-8")

            import sys
            python_exe = sys.executable

            proc = subprocess.run(
                [python_exe, str(runner_file)],
                capture_output=True,
                text=True,
                timeout=TIMEOUT_SECONDS,
                cwd=tmpdir,
                env={"PATH": "", "PYTHONPATH": ""},
            )

            stdout_lines = proc.stdout.split("\n")
            agent_stdout_lines = []
            return_value = None

            for line in stdout_lines:
                if line.startswith(SENTINEL):
                    try:
                        return_value = json.loads(line[len(SENTINEL):])
                    except json.JSONDecodeError:
                        return_value = line[len(SENTINEL):]
                else:
                    agent_stdout_lines.append(line)

            agent_stdout = "\n".join(agent_stdout_lines).rstrip("\n")

            completed_at = datetime.now(timezone.utc)
            duration_ms = int((completed_at - started_at).total_seconds() * 1000)

            execution.stdout = agent_stdout
            execution.stderr = proc.stderr
            execution.exit_code = proc.returncode
            execution.return_value = return_value
            execution.duration_ms = duration_ms
            execution.completed_at = completed_at
            execution.status = (
                ExecutionStatus.COMPLETED if proc.returncode == 0
                else ExecutionStatus.ERROR
            )

    except subprocess.TimeoutExpired:
        completed_at = datetime.now(timezone.utc)
        duration_ms = int((completed_at - started_at).total_seconds() * 1000)
        execution.status = ExecutionStatus.TIMEOUT
        execution.stderr = f"Execucao interrompida: tempo limite de {TIMEOUT_SECONDS} segundos excedido."
        execution.exit_code = -1
        execution.duration_ms = duration_ms
        execution.completed_at = completed_at

    except Exception as e:
        completed_at = datetime.now(timezone.utc)
        duration_ms = int((completed_at - started_at).total_seconds() * 1000)
        execution.status = ExecutionStatus.ERROR
        execution.stderr = str(e)
        execution.exit_code = -1
        execution.duration_ms = duration_ms
        execution.completed_at = completed_at

    finally:
        _running_agents.discard(agent_id)

    return execution
