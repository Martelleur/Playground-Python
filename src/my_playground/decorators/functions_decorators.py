from __future__ import annotations

from functools import wraps
from typing import Callable, ParamSpec, TypeVar

P = ParamSpec("P")
R = TypeVar("R")


def log_calls(fn: Callable[P, R]) -> Callable[P, R]:
    """Decorator that logs calls while preserving the function's signature."""
    @wraps(fn)  # keeps __name__, __doc__, and sets __wrapped__ for introspection
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        # Callable doesn't guarantee a __name__ attribute; fall back to the class name.
        name = getattr(fn, "__name__", fn.__class__.__name__)
        print(f"-> {name}{(args, kwargs)}")
        result = fn(*args, **kwargs)
        print(f"<- {name} -> {result!r}")
        return result
    return wrapper


def run_function_decorators() -> None:
    print("")

    # With @ notation
    @log_calls
    def add(x: int, y: int = 0) -> int:
        """Add numbers."""
        return x + y

    add(1, y=2)

    # Without @ notation
    def mul(x: int, y: int) -> int:
        return x * y

    mul = log_calls(mul)  # exactly what @log_calls above the def does
    mul(3, 4)
