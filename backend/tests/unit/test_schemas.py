from datetime import datetime, timezone

import pytest
from pydantic import ValidationError

from app.models.agent import Agent, AgentCreate, AgentSummary, AgentUpdate
from app.models.csv_file import CsvFile, ValidationStatus
from app.models.execution import Execution, ExecutionStatus, ExecuteRequest
from app.models.parameter import Parameter, ParameterType


class TestParameterSchema:
    def test_create_parameter(self):
        p = Parameter(name="age", type=ParameterType.INT, position=0)
        assert p.name == "age"
        assert p.type == ParameterType.INT
        assert p.default_value is None
        assert p.position == 0

    def test_parameter_with_default(self):
        p = Parameter(name="active", type=ParameterType.BOOL, default_value=True, position=1)
        assert p.default_value is True

    def test_parameter_type_enum(self):
        assert ParameterType.STR == "str"
        assert ParameterType.INT == "int"
        assert ParameterType.FLOAT == "float"
        assert ParameterType.BOOL == "bool"

    def test_parameter_defaults_to_str(self):
        p = Parameter(name="x", position=0)
        assert p.type == ParameterType.STR

    def test_parameter_serialization(self):
        p = Parameter(name="x", type=ParameterType.INT, default_value=42, position=0)
        data = p.model_dump()
        assert data == {"name": "x", "type": "int", "default_value": 42, "position": 0}


class TestCsvFileSchema:
    def test_create_csv_file(self):
        now = datetime.now(timezone.utc)
        csv = CsvFile(
            filename="data.csv",
            stored_path="/data/agents/1/data.csv",
            size_bytes=1024,
            row_count=100,
            columns=["name", "age"],
            uploaded_at=now,
        )
        assert csv.filename == "data.csv"
        assert csv.validation_status == ValidationStatus.PENDING
        assert csv.validation_errors == []

    def test_validation_status_enum(self):
        assert ValidationStatus.VALID == "valid"
        assert ValidationStatus.INVALID == "invalid"
        assert ValidationStatus.PENDING == "pending"


class TestExecutionSchema:
    def test_create_execution(self):
        now = datetime.now(timezone.utc)
        ex = Execution(
            id="exec-1",
            agent_id="agent-1",
            csv_row=3,
            input_values={"name": "Alice", "age": 30},
            started_at=now,
        )
        assert ex.status == ExecutionStatus.PENDING
        assert ex.stdout is None
        assert ex.return_value is None

    def test_execution_status_enum(self):
        assert ExecutionStatus.PENDING == "pending"
        assert ExecutionStatus.RUNNING == "running"
        assert ExecutionStatus.COMPLETED == "completed"
        assert ExecutionStatus.ERROR == "error"
        assert ExecutionStatus.TIMEOUT == "timeout"

    def test_execute_request(self):
        req = ExecuteRequest(row=5)
        assert req.row == 5

    def test_execute_request_requires_row(self):
        with pytest.raises(ValidationError):
            ExecuteRequest()


class TestAgentSchema:
    def test_create_agent_request(self):
        req = AgentCreate(name="Test", file_path="/path/to/agent.py")
        assert req.name == "Test"
        assert req.description is None

    def test_agent_update_all_optional(self):
        update = AgentUpdate()
        assert update.name is None
        assert update.description is None
        assert update.file_path is None

    def test_full_agent(self):
        now = datetime.now(timezone.utc)
        agent = Agent(
            id="agent-1",
            name="Test Agent",
            file_path="/path/agent.py",
            source_code="def greet(name: str): pass",
            entrypoint="greet",
            parameters=[Parameter(name="name", type=ParameterType.STR, position=0)],
            created_at=now,
            updated_at=now,
        )
        assert agent.csv_file is None
        assert len(agent.parameters) == 1

    def test_agent_summary(self):
        now = datetime.now(timezone.utc)
        summary = AgentSummary(
            id="agent-1",
            name="Test",
            entrypoint="greet",
            parameter_count=2,
            has_csv=True,
            created_at=now,
        )
        assert summary.has_csv is True
        assert summary.parameter_count == 2
