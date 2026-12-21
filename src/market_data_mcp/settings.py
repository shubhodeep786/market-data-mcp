"""Secrets come from the environment or a local .env file, never from source code."""

import os
from pathlib import Path


class Secret:
    """A value that does not show itself in logs or tracebacks."""

    def __init__(self, value: str):
        self._value = value

    def reveal(self) -> str:
        return self._value

    def __repr__(self) -> str:
        return "Secret('***')"


def api_key(name: str = "LLM_API_KEY", env_file: str = ".env") -> Secret:
    value = os.environ.get(name, "")
    if not value and Path(env_file).is_file():
        for line in Path(env_file).read_text().splitlines():
            key, _, found = line.partition("=")
            if key.strip() == name:
                value = found.strip().strip("\"'")
    if not value:
        raise RuntimeError(f"{name} is not set. Add it to .env (see .env.example).")
    return Secret(value)
