from pathlib import Path
from typing import Callable

POSTGRES_BIN_PATH: Path

def executable(name: str) -> Path: ...
def __getattr__(name: str) -> Callable[..., str]: ...
