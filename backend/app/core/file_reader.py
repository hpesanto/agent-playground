from pathlib import Path

MAX_FILE_SIZE = 500 * 1024  # 500KB


class FileReadError(Exception):
    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


def read_agent_file(file_path: str) -> str:
    path = Path(file_path)

    if not path.exists():
        raise FileReadError(f"Arquivo nao encontrado: {file_path}")

    if not path.is_file():
        raise FileReadError(f"Caminho nao aponta para um arquivo: {file_path}")

    if path.suffix != ".py":
        raise FileReadError(
            f"Apenas arquivos com extensao .py sao aceitos. Recebido: {path.suffix}"
        )

    size = path.stat().st_size
    if size > MAX_FILE_SIZE:
        raise FileReadError(
            f"Arquivo excede o limite de 500KB ({size / 1024:.1f}KB)"
        )

    return path.read_text(encoding="utf-8")
