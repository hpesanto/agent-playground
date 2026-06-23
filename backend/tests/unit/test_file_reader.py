import pytest

from app.core.file_reader import read_agent_file, FileReadError


class TestReadAgentFile:
    def test_valid_py_file(self, sample_agent_code):
        content = read_agent_file(str(sample_agent_code))
        assert "def greet" in content

    def test_file_not_found(self):
        with pytest.raises(FileReadError, match="encontrado"):
            read_agent_file("/nonexistent/path/agent.py")

    def test_not_py_extension(self, tmp_path):
        txt_file = tmp_path / "agent.txt"
        txt_file.write_text("def fn(): pass")
        with pytest.raises(FileReadError, match=".py"):
            read_agent_file(str(txt_file))

    def test_file_exceeds_500kb(self, tmp_path):
        large_file = tmp_path / "big.py"
        large_file.write_text("x = 1\n" * 100000)
        with pytest.raises(FileReadError, match="500KB"):
            read_agent_file(str(large_file))

    def test_directory_path(self, tmp_path):
        with pytest.raises(FileReadError):
            read_agent_file(str(tmp_path))
