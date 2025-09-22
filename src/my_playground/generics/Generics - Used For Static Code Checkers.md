# Generics - Used For Static COde Checkers

Python’s generics (and type hints in general) are **not enforced by the CPython runtime**. They exist mainly for **static** analysis by tools like Pyright, Mypy, IDEs, and linters. You can still introspect them at runtime (e.g., for frameworks), and there are a few limited runtime features (like `@runtime_checkable` protocols), but Python itself won’t raise type errors because of hints. ([Python documentation][1])

Below is a concise “get-productive-now” guide to Pyright, plus a few generic patterns to use.

---

# What Python guarantees (and doesn’t)

* **Runtime doesn’t enforce annotations.** They’re metadata for tools. ([Python documentation][1])
* **Generics are primarily for static checkers.** `TypeVar`, `ParamSpec`, etc., “exist primarily for the benefit of static type checkers.” ([Python documentation][1])
* **Runtime helpers do exist.**

  * `typing.get_origin` / `get_args` for introspection.
  * `@typing.runtime_checkable` lets you use `isinstance(obj, MyProtocol)` (attribute existence only; not full type checking). ([Python documentation][1])
* **You generally can’t do `isinstance(x, list[int])`.** Subscripted generics aren’t valid in `isinstance/issubclass`; use protocols or plain `list`. ([Python documentation][1])

---

# Pyright: install & run

**CLI (recommended even if you use VS Code):**

```bash
# Requires Node.js
npm i -g pyright
pyright           # run once in the project root
pyright --watch   # re-check on file changes
```

Pyright is Microsoft’s fast, standards-compliant type checker for Python, available as a CLI and language server. ([GitHub][2])

**VS Code:**

* Use **Pylance** (built on Pyright). Set:

```jsonc
// .vscode/settings.json
{ "python.analysis.typeCheckingMode": "strict" }
```

Pylance uses Pyright under the hood and exposes the `typeCheckingMode` setting. ([Visual Studio Marketplace][3])

---

# Minimal project setup

```
your_project/
├─ pyproject.toml        # or use pyrightconfig.json
├─ src/
│  └─ app.py
└─ tests/
```

**Option A — pyproject.toml**

```toml
[tool.pyright]
typeCheckingMode = "strict"
pythonVersion = "3.12"
include = ["src", "tests"]
exclude = ["**/__pycache__", ".venv"]
```

**Option B — pyrightconfig.json**

```json
{
  "typeCheckingMode": "strict",
  "pythonVersion": "3.12",
  "include": ["src", "tests"],
  "exclude": ["**/__pycache__", ".venv"]
}
```

Pyright reads `pyrightconfig.json` or `[tool.pyright]` in `pyproject.toml` from your **project root** (avoid absolute paths). ([GitHub][4])

---

# Generics you’ll actually use (with Pyright)

## 1) TypeVar for value-preserving functions

```python
from typing import TypeVar

T = TypeVar("T")

def first(xs: list[T]) -> T:
    return xs[0]
```

Pyright will infer `T` per call site and ensure return types match. `TypeVar` exists for the checker’s benefit. ([Python documentation][1])

## 2) Generic classes (PEP 695 syntax in 3.12+)

```python
# Python 3.12+
class Box[T]:
    def __init__(self, value: T): self.value = value

b: Box[int] = Box(10)      # OK
b.value = "oops"           # Pyright error
```

PEP 695 adds the concise `class Foo[T]` / `def func[T](...)` syntax. ([Python documentation][5])

## 3) Protocols (optionally runtime-checkable)

```python
from typing import Protocol, runtime_checkable

@runtime_checkable
class Closer(Protocol):
    def close(self) -> None: ...

def shutdown(x: Closer) -> None: x.close()

# At runtime:
# isinstance(obj, Closer)  # Allowed with @runtime_checkable
```

Runtime `isinstance` on protocols checks only attribute presence. Static checkers do the full type reasoning. ([Python documentation][1])

## 4) Decorators that preserve call signatures (ParamSpec)

```python
from typing import Callable, ParamSpec, TypeVar
from functools import wraps

P = ParamSpec("P")
R = TypeVar("R")

def log_calls(fn: Callable[P, R]) -> Callable[P, R]:
    @wraps(fn)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        print("calling", fn.__name__)
        return fn(*args, **kwargs)
    return wrapper
```

`ParamSpec` lets Pyright track the exact parameters through the decorator. ([Python documentation][1])

---

# Working effectively with Pyright

1. **Start “standard”, graduate to “strict”.**
   Set `typeCheckingMode` to `"standard"` or `"strict"` per project or per folder; keep vendor libs typed via stubs if needed. ([GitHub][6])

2. **Put the config in project root.** Don’t use absolute paths. ([GitHub][4])

3. **Use stubs when libraries lack types.**
   Generate a starting stub and commit it:

```bash
pyright --createstub some_lib
```

Then refine the `.pyi` files as needed. ([typing.python.org][7])

4. **Publishing libraries?** Check type completeness:

```bash
pyright --verifytypes your_package
```

(For `py.typed` packages.) ([typing.python.org][8])

5. **CI integration.** Run the CLI in CI or wire it via pre-commit (the `pyright-python` wrapper documents pre-commit config). ([GitHub][9])

---

## TL;DR

* Python’s generics are **static**, not runtime-enforced. Use a type checker (Pyright) to get safety. ([Python documentation][1])
* Learn the everyday trio: **TypeVar** (generic values), **Protocol** (interfaces; `@runtime_checkable` if you need `isinstance`), and **ParamSpec** (decorators that keep signatures). ([Python documentation][1])
* Set up Pyright once (config in project root), and you’ll get fast, precise feedback while coding. ([GitHub][2])

If you want, tell me your current editor and Python version and I’ll tailor a minimal config + a small “failing/passing” generics example you can drop into your repo.

[1]: https://docs.python.org/3/library/typing.html "typing — Support for type hints — Python 3.13.7 documentation"
[2]: https://github.com/microsoft/pyright?utm_source=chatgpt.com "microsoft/pyright: Static Type Checker for Python"
[3]: https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance&utm_source=chatgpt.com "Pylance"
[4]: https://github.com/microsoft/pyright/discussions/6765?utm_source=chatgpt.com "Is pyrightconfig.json parsed in VSCode if it's not in the root ..."
[5]: https://docs.python.org/3/whatsnew/3.12.html?utm_source=chatgpt.com "What's New In Python 3.12"
[6]: https://github.com/microsoft/pyright/discussions/8351?utm_source=chatgpt.com "[Need help] About pyrightconfig.json #8351"
[7]: https://typing.python.org/en/latest/guides/writing_stubs.html?utm_source=chatgpt.com "Writing and Maintaining Stub Files — typing documentation"
[8]: https://typing.python.org/en/latest/reference/quality.html?utm_source=chatgpt.com "Testing and Ensuring Type Annotation Quality"
[9]: https://raw.githubusercontent.com/microsoft/pyright/main/docs/ci-integration.md?utm_source=chatgpt.com "https://raw.githubusercontent.com/microsoft/pyrigh..."
