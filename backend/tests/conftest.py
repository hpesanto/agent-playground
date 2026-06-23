import shutil
import tempfile
from pathlib import Path

import pytest

from app.storage.local import LocalStorage


@pytest.fixture
def tmp_data_dir(tmp_path):
    return tmp_path


@pytest.fixture
def storage(tmp_data_dir):
    return LocalStorage(data_dir=tmp_data_dir)


@pytest.fixture
def sample_agent_code(tmp_path):
    code = '''def greet(name: str, age: int, active: bool = True) -> str:
    if active:
        return f"Hello {name}, you are {age} years old!"
    return f"Goodbye {name}"
'''
    file_path = tmp_path / "test_agent.py"
    file_path.write_text(code, encoding="utf-8")
    return file_path


@pytest.fixture
def sample_csv(tmp_path):
    content = "name,age,active\nAlice,30,true\nBob,25,false\nCarol,35,true\n"
    file_path = tmp_path / "test_data.csv"
    file_path.write_text(content, encoding="utf-8")
    return file_path
