import pytest

from app.core.parser import parse_agent_code, ParsingError


class TestParseAgentCode:
    def test_single_function_with_types(self):
        code = 'def greet(name: str, age: int) -> str:\n    return f"Hello {name}"'
        result = parse_agent_code(code)
        assert result.entrypoint == "greet"
        assert len(result.parameters) == 2
        assert result.parameters[0].name == "name"
        assert result.parameters[0].type == "str"
        assert result.parameters[1].name == "age"
        assert result.parameters[1].type == "int"

    def test_function_with_defaults(self):
        code = "def process(x: int, flag: bool = True, label: str = 'test'):\n    pass"
        result = parse_agent_code(code)
        assert result.parameters[0].default_value is None
        assert result.parameters[1].default_value is True
        assert result.parameters[2].default_value == "test"

    def test_all_native_types(self):
        code = "def fn(a: str, b: int, c: float, d: bool):\n    pass"
        result = parse_agent_code(code)
        types = [p.type for p in result.parameters]
        assert types == ["str", "int", "float", "bool"]

    def test_unsupported_type_defaults_to_str(self):
        code = "def fn(data: list, config: dict):\n    pass"
        result = parse_agent_code(code)
        assert result.parameters[0].type == "str"
        assert result.parameters[1].type == "str"

    def test_no_annotation_defaults_to_str(self):
        code = "def fn(x, y):\n    pass"
        result = parse_agent_code(code)
        assert result.parameters[0].type == "str"
        assert result.parameters[1].type == "str"

    def test_multiple_functions_uses_first_public(self):
        code = "def _private():\n    pass\n\ndef public_one(a: str):\n    pass\n\ndef public_two(b: int):\n    pass"
        result = parse_agent_code(code)
        assert result.entrypoint == "public_one"
        assert len(result.parameters) == 1

    def test_no_public_function_raises(self):
        code = "def _private():\n    pass\n\nx = 42"
        with pytest.raises(ParsingError, match="funcao"):
            parse_agent_code(code)

    def test_empty_code_raises(self):
        with pytest.raises(ParsingError):
            parse_agent_code("")

    def test_syntax_error_raises_with_line(self):
        code = "def broken(\n    pass"
        with pytest.raises(ParsingError) as exc_info:
            parse_agent_code(code)
        assert exc_info.value.line is not None

    def test_function_no_params(self):
        code = "def run():\n    pass"
        result = parse_agent_code(code)
        assert result.entrypoint == "run"
        assert len(result.parameters) == 0

    def test_position_ordering(self):
        code = "def fn(a: str, b: int, c: float):\n    pass"
        result = parse_agent_code(code)
        positions = [p.position for p in result.parameters]
        assert positions == [0, 1, 2]
