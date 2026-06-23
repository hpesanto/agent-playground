import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage.local import LocalStorage


@pytest.fixture(autouse=True)
def setup_storage(tmp_path, monkeypatch):
    storage = LocalStorage(data_dir=tmp_path)
    monkeypatch.setattr("app.api.agents.storage", storage)
    monkeypatch.setattr("app.api.csv_files.storage", storage)
    monkeypatch.setattr("app.api.executions.storage", storage)
    return storage


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture
def agent_file(tmp_path):
    code = '''def greet(name: str, age: int, active: bool = True) -> str:
    if active:
        return f"Hello {name}, you are {age} years old!"
    return f"Goodbye {name}"
'''
    path = tmp_path / "agent.py"
    path.write_text(code, encoding="utf-8")
    return str(path)


@pytest.fixture
def csv_file(tmp_path):
    content = "name,age,active\nAlice,30,true\nBob,25,false\nCarol,35,true\n"
    path = tmp_path / "data.csv"
    path.write_text(content, encoding="utf-8")
    return path


class TestFullFlow:
    def test_register_agent(self, client, agent_file):
        res = client.post("/api/v1/agents", json={
            "name": "Test Greeter",
            "file_path": agent_file,
        })
        assert res.status_code == 201
        data = res.json()
        assert data["name"] == "Test Greeter"
        assert data["entrypoint"] == "greet"
        assert len(data["parameters"]) == 3
        assert data["parameters"][0]["name"] == "name"
        assert data["parameters"][0]["type"] == "str"
        assert data["parameters"][1]["name"] == "age"
        assert data["parameters"][1]["type"] == "int"
        assert data["parameters"][2]["name"] == "active"
        assert data["parameters"][2]["type"] == "bool"
        assert data["parameters"][2]["default_value"] is True
        assert data["source_code"] is not None

    def test_register_invalid_file(self, client):
        res = client.post("/api/v1/agents", json={
            "name": "Bad Agent",
            "file_path": "/nonexistent/agent.py",
        })
        assert res.status_code == 400

    def test_upload_csv(self, client, agent_file, csv_file):
        agent_res = client.post("/api/v1/agents", json={
            "name": "CSV Test",
            "file_path": agent_file,
        })
        agent_id = agent_res.json()["id"]

        with open(csv_file, "rb") as f:
            res = client.post(
                f"/api/v1/agents/{agent_id}/csv",
                files={"csv_file": ("data.csv", f, "text/csv")},
            )
        assert res.status_code == 200
        data = res.json()
        assert data["validation_status"] == "valid"
        assert data["row_count"] == 3
        assert len(data["preview"]) == 3

    def test_execute_by_row(self, client, agent_file, csv_file):
        agent_res = client.post("/api/v1/agents", json={
            "name": "Exec Test",
            "file_path": agent_file,
        })
        agent_id = agent_res.json()["id"]

        with open(csv_file, "rb") as f:
            client.post(
                f"/api/v1/agents/{agent_id}/csv",
                files={"csv_file": ("data.csv", f, "text/csv")},
            )

        exec_res = client.post(f"/api/v1/agents/{agent_id}/execute", json={"row": 1})
        assert exec_res.status_code == 202
        data = exec_res.json()
        assert data["status"] == "completed"
        assert data["exit_code"] == 0
        assert data["return_value"] == "Hello Alice, you are 30 years old!"
        assert data["csv_row"] == 1

    def test_execute_row_2(self, client, agent_file, csv_file):
        agent_res = client.post("/api/v1/agents", json={
            "name": "Row2 Test",
            "file_path": agent_file,
        })
        agent_id = agent_res.json()["id"]

        with open(csv_file, "rb") as f:
            client.post(
                f"/api/v1/agents/{agent_id}/csv",
                files={"csv_file": ("data.csv", f, "text/csv")},
            )

        exec_res = client.post(f"/api/v1/agents/{agent_id}/execute", json={"row": 2})
        data = exec_res.json()
        assert data["return_value"] == "Goodbye Bob"

    def test_execute_invalid_row(self, client, agent_file, csv_file):
        agent_res = client.post("/api/v1/agents", json={
            "name": "Invalid Row",
            "file_path": agent_file,
        })
        agent_id = agent_res.json()["id"]

        with open(csv_file, "rb") as f:
            client.post(
                f"/api/v1/agents/{agent_id}/csv",
                files={"csv_file": ("data.csv", f, "text/csv")},
            )

        exec_res = client.post(f"/api/v1/agents/{agent_id}/execute", json={"row": 99})
        assert exec_res.status_code == 400

    def test_execution_history(self, client, agent_file, csv_file):
        agent_res = client.post("/api/v1/agents", json={
            "name": "History Test",
            "file_path": agent_file,
        })
        agent_id = agent_res.json()["id"]

        with open(csv_file, "rb") as f:
            client.post(
                f"/api/v1/agents/{agent_id}/csv",
                files={"csv_file": ("data.csv", f, "text/csv")},
            )

        client.post(f"/api/v1/agents/{agent_id}/execute", json={"row": 1})
        client.post(f"/api/v1/agents/{agent_id}/execute", json={"row": 2})

        history_res = client.get(f"/api/v1/agents/{agent_id}/executions")
        assert history_res.status_code == 200
        data = history_res.json()
        assert data["total"] == 2

    def test_get_execution_by_id(self, client, agent_file, csv_file):
        agent_res = client.post("/api/v1/agents", json={
            "name": "GetExec Test",
            "file_path": agent_file,
        })
        agent_id = agent_res.json()["id"]

        with open(csv_file, "rb") as f:
            client.post(
                f"/api/v1/agents/{agent_id}/csv",
                files={"csv_file": ("data.csv", f, "text/csv")},
            )

        exec_res = client.post(f"/api/v1/agents/{agent_id}/execute", json={"row": 1})
        exec_id = exec_res.json()["id"]

        get_res = client.get(f"/api/v1/executions/{exec_id}")
        assert get_res.status_code == 200
        assert get_res.json()["status"] == "completed"

    def test_agent_crud(self, client, agent_file):
        create_res = client.post("/api/v1/agents", json={
            "name": "CRUD Agent",
            "file_path": agent_file,
        })
        agent_id = create_res.json()["id"]

        list_res = client.get("/api/v1/agents")
        assert any(a["id"] == agent_id for a in list_res.json())

        update_res = client.patch(f"/api/v1/agents/{agent_id}", json={
            "name": "Updated Agent",
        })
        assert update_res.json()["name"] == "Updated Agent"

        delete_res = client.delete(f"/api/v1/agents/{agent_id}")
        assert delete_res.status_code == 204

        get_res = client.get(f"/api/v1/agents/{agent_id}")
        assert get_res.status_code == 404
