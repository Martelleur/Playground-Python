from functools import wraps
from typing import Callable, TypeVar, ParamSpec  # ParamSpec: Python 3.10+. On 3.8/3.9 use typing_extensions.

P = ParamSpec("P")
R = TypeVar("R")

def log_calls(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        print(f"-> {fn.__name__}{args, kwargs}")
        result = fn(*args, **kwargs)
        print(f"<- {fn.__name__} -> {result!r}")
        return result
    return wrapper


def run_function_decorators():
    print("")
    # # With @ notation
    # @log_calls
    # def add(x: int, y: int = 0) -> int:
    #     "Add numbers."
    #     return x + y

    # add(1, y=2)

    # Without @ notation
    def mul(x: int, y: int) -> int:
        return x * y

    mul = log_calls(mul)     # exactly what @log_calls above the def does
    mul(3, 4)
