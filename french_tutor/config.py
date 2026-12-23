import os


def require(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f'{name} is not set')
    return value
