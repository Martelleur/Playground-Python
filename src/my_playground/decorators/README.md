# Python Decorators

great questions — decorators feel “magical” until you pin down two simple facts:

1. a decorator is just a callable that takes a function (or a class) and returns a new function (or class).
2. the `@` line is only syntactic sugar for re-assignment.

Below I’ll show (a) a function decorator and (b) a class decorator — each used with `@` and without — and explain how/why the original call signature still works.

---

# 1) Function decorators

### A practical decorator that preserves signature & type hints

```python
from functools import wraps
from typing import Callable, TypeVar, ParamSpec  # ParamSpec: Python 3.10+. On 3.8/3.9 use typing_extensions.

P = ParamSpec("P")
R = TypeVar("R")

def log_calls(fn: Callable[P, R]) -> Callable[P, R]:
    @wraps(fn)  # copies metadata and sets __wrapped__ so inspect/IDE sees the original signature
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print(f"→ {fn.__name__}{args, kwargs}")
        result = fn(*args, **kwargs)   # forward the same arguments through unchanged
        print(f"← {fn.__name__} -> {result!r}")
        return result
    return wrapper
```

### Using it **with** `@`

```python
@log_calls
def add(x: int, y: int = 0) -> int:
    "Add numbers."
    return x + y

add(1, y=2)  # caller uses the same signature (x, y=0) as before
```

### Using it **without** `@` (the sugar spelled out)

```python
def mul(x: int, y: int) -> int:
    return x * y

mul = log_calls(mul)     # exactly what @log_calls above the def does
mul(3, 4)
```

### Why the **same call signature** still works

* At runtime, the wrapper accepts `*args, **kwargs` and passes them straight to the original (`fn(*args, **kwargs)`), so any call that used to work still works.
* For **introspection & tooling**, `@wraps(fn)` puts the original function in `wrapper.__wrapped__`. The `inspect.signature()` machinery and many IDEs look at `__wrapped__`, so they still show `add(x: int, y: int = 0) -> int` instead of `(*args, **kwargs)`.
* For **static typing**, `ParamSpec`/`TypeVar` makes `log_calls` type-preserving: your decorator returns a `Callable[P, R]`, i.e., “same params, same return type”.

> If you omit `@wraps`, calling still works, but introspection will show `(*args, **kwargs)` and you’ll lose docstring/name unless you copy them manually.

---

# 2) Class decorators (decorating a **class**)

A class decorator receives the class object and must return a class object (often the same one, possibly modified).

### Example: wrap `__init__` to log construction (signature preserved)

```python
from functools import wraps

def log_init(cls):
    original_init = cls.__init__

    @wraps(original_init)
    def __init__(self, *args, **kwargs):
        print(f"constructing {cls.__name__}{args, kwargs}")
        original_init(self, *args, **kwargs)
    cls.__init__ = __init__
    return cls
```

### Using it **with** `@`

```python
@log_init
class User:
    def __init__(self, name: str, age: int = 0):
        self.name = name
        self.age = age

u = User("Ana", age=3)  # same constructor signature as before
```

### Using it **without** `@`

```python
class Product:
    def __init__(self, sku: str, price: float):
        self.sku = sku
        self.price = price

Product = log_init(Product)  # equivalent to putting @log_init above class Product
p = Product("ABC-123", 9.99)
```

### Why the constructor’s signature still works

* The class itself is still callable in the same way — we only swapped out `__init__` with a wrapper that forwards the original `*args/**kwargs` to `original_init`.
* `@wraps(original_init)` lets `inspect.signature(Product.__init__)` report the original `(sku: str, price: float)` instead of `(*args, **kwargs)`.

> Many real-world class decorators (e.g., `@dataclass`) mutate and return the same class object, leaving construction syntax unchanged while adding methods like `__init__`, `__repr__`, etc.

---

# 3) “Is a class just a function in Python?”

No. A class is an object (usually of type `type`) created by executing a `class` block. Classes are **callable**, but they’re not functions. When you “call” a class, Python actually calls its metaclass’ `__call__` (for normal classes, `type.__call__`), which constructs the instance by invoking `__new__` and then `__init__`. That’s why `callable(MyClass)` is `True`, yet `isinstance(MyClass, type)` (not `function`).

---

## Quick mental model

* `@dec` above a `def` means `func = dec(func)`.
* `@dec` above a `class` means `Cls = dec(Cls)`.
* Keep calls the same by forwarding `*args/**kwargs`.
* Keep *signatures* visible to tools by using `functools.wraps` (for functions/methods) and by not changing what the class returns unless you mean to.
* Keep *type hints* with `ParamSpec`/`TypeVar`.

---

## References

* Python Language Reference — Function definitions & decorator syntax:
  [https://docs.python.org/3/reference/compound\_stmts.html#function-definitions](https://docs.python.org/3/reference/compound_stmts.html#function-definitions)
* Python Language Reference — Class definitions:
  [https://docs.python.org/3/reference/compound\_stmts.html#class-definitions](https://docs.python.org/3/reference/compound_stmts.html#class-definitions)
* `functools.wraps` / `update_wrapper` (and `__wrapped__` behavior):
  [https://docs.python.org/3/library/functools.html#functools.wraps](https://docs.python.org/3/library/functools.html#functools.wraps)
* `inspect.signature` unwrapping via `__wrapped__`:
  [https://docs.python.org/3/library/inspect.html#inspect.signature](https://docs.python.org/3/library/inspect.html#inspect.signature)
* Data model — instance creation via `type.__call__`, `__new__`, `__init__`:
  [https://docs.python.org/3/reference/datamodel.html#object.\_\_new](https://docs.python.org/3/reference/datamodel.html#object.__new)\_\_
* `dataclasses` (a real class decorator in the stdlib):
  [https://docs.python.org/3/library/dataclasses.html](https://docs.python.org/3/library/dataclasses.html)

If you’d like, I can show the `inspect.signature` output for the examples (with and without `wraps`) so you can see the difference.
