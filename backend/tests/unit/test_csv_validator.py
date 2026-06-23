import pytest

from app.core.csv_validator import validate_csv, CsvValidationError
from app.models.parameter import Parameter, ParameterType


@pytest.fixture
def params():
    return [
        Parameter(name="name", type=ParameterType.STR, position=0),
        Parameter(name="age", type=ParameterType.INT, position=1),
    ]


class TestValidateCsv:
    def test_valid_csv(self, params, sample_csv):
        result = validate_csv(str(sample_csv), params)
        assert result.row_count == 3
        assert result.columns == ["name", "age", "active"]

    def test_matching_columns(self, tmp_path):
        csv_path = tmp_path / "data.csv"
        csv_path.write_text("x,y\n1,2\n", encoding="utf-8")
        params = [
            Parameter(name="x", type=ParameterType.INT, position=0),
            Parameter(name="y", type=ParameterType.INT, position=1),
        ]
        result = validate_csv(str(csv_path), params)
        assert result.validation_status == "valid"

    def test_missing_columns(self, tmp_path):
        csv_path = tmp_path / "data.csv"
        csv_path.write_text("name\nAlice\n", encoding="utf-8")
        params = [
            Parameter(name="name", type=ParameterType.STR, position=0),
            Parameter(name="age", type=ParameterType.INT, position=1),
        ]
        result = validate_csv(str(csv_path), params)
        assert result.validation_status == "invalid"
        assert any("age" in e for e in result.validation_errors)

    def test_extra_columns_accepted(self, tmp_path):
        csv_path = tmp_path / "data.csv"
        csv_path.write_text("name,age,extra\nAlice,30,foo\n", encoding="utf-8")
        params = [
            Parameter(name="name", type=ParameterType.STR, position=0),
            Parameter(name="age", type=ParameterType.INT, position=1),
        ]
        result = validate_csv(str(csv_path), params)
        assert result.validation_status == "valid"

    def test_file_too_large(self, tmp_path):
        csv_path = tmp_path / "big.csv"
        csv_path.write_bytes(b"x\n" + b"a\n" * 6_000_000)
        params = [Parameter(name="x", type=ParameterType.STR, position=0)]
        with pytest.raises(CsvValidationError, match="10MB"):
            validate_csv(str(csv_path), params)

    def test_empty_csv(self, tmp_path):
        csv_path = tmp_path / "empty.csv"
        csv_path.write_text("", encoding="utf-8")
        params = [Parameter(name="x", type=ParameterType.STR, position=0)]
        with pytest.raises(CsvValidationError, match="vazio"):
            validate_csv(str(csv_path), params)

    def test_preview_rows(self, tmp_path):
        csv_path = tmp_path / "data.csv"
        lines = ["x\n"] + [f"{i}\n" for i in range(10)]
        csv_path.write_text("".join(lines), encoding="utf-8")
        params = [Parameter(name="x", type=ParameterType.STR, position=0)]
        result = validate_csv(str(csv_path), params)
        assert len(result.preview) <= 5
