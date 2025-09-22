from __future__ import annotations

from functools import wraps
from typing import Any, Callable, TypeVar, cast

C = TypeVar("C", bound=type[Any])

def log_init(cls: C) -> C:
    # Treat __init__ as a normal callable taking (self, *args, **kwargs)
    original_init = cast(Callable[..., None], cls.__init__)

    @wraps(original_init)
    def __init__(self: Any, *args: Any, **kwargs: Any) -> None:
        print(f"constructing {cls.__name__}{(args, kwargs)}")
        original_init(self, *args, **kwargs)

    # Dynamic mutation: tell the checker we're doing this intentionally.
    setattr(cast(Any, cls), "__init__", __init__)
    return cls


def run_class_decorators() -> None:
    # With @
    @log_init
    class User:
        def __init__(self, name: str, age: int = 0) -> None:
            self.name = name
            self.age = age

    u = User("Ana", age=3)
    print(u)

    # Without @
    class Product:
        def __init__(self, sku: str, price: float) -> None:
            self.sku = sku
            self.price = price

    Product = log_init(Product)
    p = Product("ABC-123", 9.99)
    print(p)
