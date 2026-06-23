import json
import shutil
from datetime import datetime
from pathlib import Path

from app.models.agent import Agent
from app.models.execution import Execution


class LocalStorage:
    def __init__(self, data_dir: Path | str = "data"):
        self.data_dir = Path(data_dir)
        self.agents_dir = self.data_dir / "agents"
        self.executions_dir = self.data_dir / "executions"
        self.agents_dir.mkdir(parents=True, exist_ok=True)
        self.executions_dir.mkdir(parents=True, exist_ok=True)

    def _agent_dir(self, agent_id: str) -> Path:
        return self.agents_dir / agent_id

    def _agent_json(self, agent_id: str) -> Path:
        return self._agent_dir(agent_id) / "agent.json"

    def _source_file(self, agent_id: str) -> Path:
        return self._agent_dir(agent_id) / "source.py"

    def _csv_file(self, agent_id: str) -> Path:
        return self._agent_dir(agent_id) / "data.csv"

    def _execution_json(self, execution_id: str) -> Path:
        return self.executions_dir / f"{execution_id}.json"

    def save_agent(self, agent: Agent) -> None:
        agent_dir = self._agent_dir(agent.id)
        agent_dir.mkdir(parents=True, exist_ok=True)
        self._agent_json(agent.id).write_text(
            agent.model_dump_json(indent=2), encoding="utf-8"
        )
        self._source_file(agent.id).write_text(
            agent.source_code, encoding="utf-8"
        )

    def get_agent(self, agent_id: str) -> Agent | None:
        path = self._agent_json(agent_id)
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return Agent.model_validate(data)

    def list_agents(self) -> list[Agent]:
        agents = []
        if not self.agents_dir.exists():
            return agents
        for agent_dir in sorted(self.agents_dir.iterdir()):
            json_path = agent_dir / "agent.json"
            if json_path.exists():
                data = json.loads(json_path.read_text(encoding="utf-8"))
                agents.append(Agent.model_validate(data))
        return agents

    def delete_agent(self, agent_id: str) -> bool:
        agent_dir = self._agent_dir(agent_id)
        if not agent_dir.exists():
            return False
        shutil.rmtree(agent_dir)
        for exec_path in self.executions_dir.glob("*.json"):
            data = json.loads(exec_path.read_text(encoding="utf-8"))
            if data.get("agent_id") == agent_id:
                exec_path.unlink()
        return True

    def save_csv(self, agent_id: str, content: bytes, filename: str) -> Path:
        csv_path = self._csv_file(agent_id)
        csv_path.write_bytes(content)
        return csv_path

    def get_csv_path(self, agent_id: str) -> Path | None:
        path = self._csv_file(agent_id)
        return path if path.exists() else None

    def save_execution(self, execution: Execution) -> None:
        self._execution_json(execution.id).write_text(
            execution.model_dump_json(indent=2), encoding="utf-8"
        )

    def get_execution(self, execution_id: str) -> Execution | None:
        path = self._execution_json(execution_id)
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return Execution.model_validate(data)

    def list_executions(
        self,
        agent_id: str,
        status: str | None = None,
        from_date: datetime | None = None,
        to_date: datetime | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[Execution], int]:
        executions = []
        for exec_path in self.executions_dir.glob("*.json"):
            data = json.loads(exec_path.read_text(encoding="utf-8"))
            if data.get("agent_id") != agent_id:
                continue
            ex = Execution.model_validate(data)
            if status and ex.status != status:
                continue
            if from_date and ex.started_at < from_date:
                continue
            if to_date and ex.started_at > to_date:
                continue
            executions.append(ex)
        executions.sort(key=lambda e: e.started_at, reverse=True)
        total = len(executions)
        return executions[offset : offset + limit], total
