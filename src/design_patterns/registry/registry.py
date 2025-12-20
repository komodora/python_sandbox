from collections.abc import Callable
from functools import wraps
from typing import Any

type Data = dict[str, Any]
type HandlerFn = Callable[[Data], None]

_registry: dict[str, HandlerFn] = {}


def register_handler(format: str) -> Callable[[HandlerFn], HandlerFn]:  # noqa: A002
    def decorator(fn: HandlerFn) -> HandlerFn:
        @wraps(fn)
        def wrapper(data: Data) -> None:
            return fn(data)

        _registry[format] = wrapper
        return wrapper

    return decorator


def get_handler(format: str) -> HandlerFn:  # noqa: A002
    handler = _registry.get(format)
    if handler is None:
        msg = f"Unsupported format: {format}"
        raise ValueError(msg)
    return handler
