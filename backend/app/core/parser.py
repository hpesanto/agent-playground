import ast
from dataclasses import dataclass

from app.models.parameter import Parameter, ParameterType

SUPPORTED_TYPES = {"str", "int", "float", "bool"}

TYPE_MAP = {
    "str": ParameterType.STR,
    "int": ParameterType.INT,
    "float": ParameterType.FLOAT,
    "bool": ParameterType.BOOL,
}


class ParsingError(Exception):
    def __init__(self, message: str, line: int | None = None):
        self.message = message
        self.line = line
        super().__init__(message)


@dataclass
class ParseResult:
    entrypoint: str
    parameters: list[Parameter]


def _extract_default(node: ast.expr) -> object:
    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.NameConstant):
        return node.value
    return repr(ast.dump(node))


def parse_agent_code(source: str) -> ParseResult:
    if not source.strip():
        raise ParsingError("Codigo vazio. Nenhuma funcao encontrada.")

    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        raise ParsingError(
            f"Erro de sintaxe na linha {e.lineno}: {e.msg}",
            line=e.lineno,
        )

    for node in ast.iter_child_nodes(tree):
        if isinstance(node, ast.FunctionDef) and not node.name.startswith("_"):
            return _extract_function(node)

    raise ParsingError(
        "Nenhuma funcao publica encontrada no codigo. "
        "O arquivo deve conter ao menos uma funcao que nao comece com '_'."
    )


def _extract_function(func_node: ast.FunctionDef) -> ParseResult:
    args = func_node.args
    parameters: list[Parameter] = []

    num_defaults = len(args.defaults)
    num_args = len(args.args)
    default_offset = num_args - num_defaults

    for i, arg in enumerate(args.args):
        param_type = ParameterType.STR
        if arg.annotation and isinstance(arg.annotation, ast.Name):
            type_name = arg.annotation.id
            param_type = TYPE_MAP.get(type_name, ParameterType.STR)

        default_value = None
        default_index = i - default_offset
        if default_index >= 0:
            default_value = _extract_default(args.defaults[default_index])

        parameters.append(
            Parameter(
                name=arg.arg,
                type=param_type,
                default_value=default_value,
                position=i,
            )
        )

    return ParseResult(entrypoint=func_node.name, parameters=parameters)
