# Static Type Checker

**Pylance** is powered by **Pyright**. That means your editor feedback today is Pyright, while CI uses Mypy, so you’re seeing two (mostly compatible) interpretations of the same typing rules.

## How compatible?

**Broadly compatible**: Both implement the standard typing PEPs (PEP 484/544/etc.), consume Typeshed stubs, and aim to follow the typing spec. Day-to-day annotations generally work the same. ([Typing Documentation][1])

**Important differences to know:**

* **Plugins**: Mypy has a plugin system (e.g., `pydantic`, `django-stubs`); Pyright doesn’t load Mypy plugins. Libraries increasingly use PEP 681 (`@dataclass_transform`) so checkers work without plugins, and Pyright was the reference implementation for that PEP. ([GitHub][2])
* **PEP 695 (3.12 generics syntax)**: Both support it now (Mypy since 1.12 by default; Pyright supported it early). ([mypy-lang.blogspot.com][3])
* **Config format**:

  * Pyright: `pyrightconfig.json` or `[tool.pyright]` in `pyproject.toml`. ([GitHub][4])
  * Mypy: `[tool.mypy]` in `pyproject.toml` (or `mypy.ini`, `setup.cfg`). ([mypy.readthedocs.io][5])
* **Ecosystem/behavior**: You will see occasional discrepancies (narrowing, inference edge cases, etc.). Many teams either pick one as the “CI truth” or run both temporarily to spot gaps. ([Discussions on Python.org][6])
* **Performance & editor parity**: Pyright is designed for high performance and is exactly what Pylance uses; using Pyright in CI gives you “same engine in editor and CI.” ([GitHub][7])

---

## Keep Mypy in CI, or switch to Pyright, or run both?

**Option A — Keep Mypy in CI (what you have now).**
Pros: plugin ecosystem; conservative defaults. Cons: occasional disagreements with your VS Code diagnostics (Pyright). ([mypy.readthedocs.io][5])

**Option B — Use Pyright in CI for parity with Pylance.**
Pros: same checker in editor & CI, fast runs. No plugin setup. ([GitHub][7])

**Option C — Run both for a while.**
Pros: catch more issues; compare signals. Cons: more noise; two configs to maintain. Community experience is mixed here. ([Discussions on Python.org][6])

---

## “I don’t want to install Pyright globally.” Easy.

You’ve got three good, **non-global** ways to run Pyright in CI:

### 1) `npx` (no global install)

```yaml
# .github/workflows/types.yml
name: types
on: [push, pull_request]
jobs:
  pyright:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with: { node-version: '20' }
      - run: npx -y pyright
```

(Official docs include CI snippets; `npx` pulls the CLI without a global install.) ([GitHub][8])

### 2) Python wrapper (`pip install pyright`), still no global Node

```bash
pip install --upgrade pyright[nodejs]
pyright
```

This wrapper venders the Node runtime if needed; great for Python-only environments, and there’s a maintained **pre-commit** hook too. ([GitHub][9])

**Pre-commit example**

```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/RobertCraigie/pyright-python
    rev: v1.1.405
    hooks:
      - id: pyright
```

([GitHub][9])

### 3) Project devDependency + `npm run types`

```bash
npm i -D pyright
npx pyright          # or: npm run types
```

Same benefit—no global install. (Pyright is published on npm.) ([GitHub][7])

---

## Minimal config examples (to align tools)

**Pyright (`pyproject.toml`)**

```toml
[tool.pyright]
typeCheckingMode = "strict"
pythonVersion = "3.12"
include = ["src", "tests"]
exclude = ["**/__pycache__", ".venv"]
# If CI/virtualenv resolution is needed:
# venvPath = "."
# venv = ".venv"
```

([GitHub][4])

**Mypy (`pyproject.toml`)**

```toml
[tool.mypy]
python_version = "3.12"
strict = true
warn_unused_ignores = true
disallow_untyped_defs = true
exclude = '(^\.venv/|/__pycache__/)'
```

([mypy.readthedocs.io][5])

---

## Commands

`poetry run pyright`

`poetry run pyright <path>`

`poetry run pyright src/my_playground/generics/`

`poetry run pyright --help`

## Practical recommendation

Because you already use **Pylance**, the **simplest way to remove surprises** is to add **Pyright** to CI (via `npx` or the Python wrapper) and make it the gate. If you rely on Mypy-only plugins, keep Mypy too (or just for the plugin-reliant subpackages). ([Visual Studio Marketplace][10])

---

### References

* **Pylance uses Pyright** (official VS Code marketplace page). ([Visual Studio Marketplace][10])
* **Pyright repo + docs** (design/performance; config). ([GitHub][7])
* **Mypy config** (`pyproject.toml` / `mypy.ini` / `setup.cfg`). ([mypy.readthedocs.io][5])
* **Typeshed (used by checkers)**. ([GitHub][11])
* **PEP 681** (`dataclass_transform`, Pyright ref impl). ([Python Enhancement Proposals (PEPs)][12])
* **PEP 695** (3.12 generics) — Mypy 1.12 enables by default; Pyright supported early. ([mypy-lang.blogspot.com][3])
* **Pyright in CI / pre-commit** (official docs & wrapper). ([GitHub][8])

If you want, I can spit out ready-to-drop files for your repo (CI workflow, `pyproject.toml` sections, and a `pre-commit` snippet) tuned to your package layout.

[1]: https://typing.python.org/en/latest/spec/?utm_source=chatgpt.com "Specification for the Python type system"
[2]: https://github.com/microsoft/pyright/issues/637?utm_source=chatgpt.com "Plugins OR mypy integration OR ideas for custom classes"
[3]: https://mypy-lang.blogspot.com/2024/?utm_source=chatgpt.com "The Mypy Blog: 2024"
[4]: https://raw.githubusercontent.com/microsoft/pyright/main/docs/configuration.md?utm_source=chatgpt.com "https://raw.githubusercontent.com/microsoft/pyrigh..."
[5]: https://mypy.readthedocs.io/en/stable/config_file.html?utm_source=chatgpt.com "The mypy configuration file - mypy 1.18.2 documentation"
[6]: https://discuss.python.org/t/mypy-vs-pyright-in-practice/75984?utm_source=chatgpt.com "Mypy vs pyright in practice"
[7]: https://github.com/microsoft/pyright "GitHub - microsoft/pyright: Static Type Checker for Python"
[8]: https://raw.githubusercontent.com/microsoft/pyright/main/docs/ci-integration.md?utm_source=chatgpt.com "https://raw.githubusercontent.com/microsoft/pyrigh..."
[9]: https://github.com/RobertCraigie/pyright-python "GitHub - RobertCraigie/pyright-python: Python command line wrapper for pyright, a static type checker"
[10]: https://marketplace.visualstudio.com/items?itemName=ms-python.vscode-pylance&utm_source=chatgpt.com "Pylance"
[11]: https://github.com/python/typeshed?utm_source=chatgpt.com "python/typeshed: Collection of library stubs ..."
[12]: https://peps.python.org/pep-0681/?utm_source=chatgpt.com "PEP 681 – Data Class Transforms"
