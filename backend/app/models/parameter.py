from enum import Enum
from typing import Any

from pydantic import BaseModel


class ParameterType(str, Enum):
    STR = "str"
    INT = "int"
    FLOAT = "float"
    BOOL = "bool"


class Parameter(BaseModel):
    name: str
    type: ParameterType = ParameterType.STR
    default_value: Any = None
    position: int
