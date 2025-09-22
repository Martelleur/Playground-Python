# Python Generics vs .NET


---

# TL;DR mapping

| Concept                     | .NET (C#)                                            | Python typing                                                                                                                          |
| --------------------------- | ---------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Covariant generic           | `interface IProducer<out T> { T Get(); }`            | `T_co = TypeVar("T_co", covariant=True)` then `class Producer(Generic[T_co]): def get(self) -> T_co: ...`                              |
| Contravariant generic       | `interface IConsumer<in T> { void Put(T x); }`       | `T_contra = TypeVar("T_contra", contravariant=True)` then `class Consumer(Generic[T_contra]): def put(self, x: T_contra) -> None: ...` |
| Invariant generic (default) | `class Box<T> { T Get(); void Put(T); }`             | `T = TypeVar("T")` then `class Box(Generic[T]): def get(self)->T; def put(self, x:T)->None`                                            |
| Where variance lives        | Declared on **interfaces/delegates** with `out`/`in` | Declared on the **TypeVar** (`covariant=True` / `contravariant=True`) and must match how `T` is used                                   |
| Enforced by                 | Compiler + runtime type system                       | **Static type checker only** (mypy/pyright); at runtime it’s just Python objects                                                       |

Refs: PEP 484 (TypeVar variance), PEP 544 (Protocols), Python typing docs, mypy generics docs. ([Python Enhancement Proposals (PEPs)][1])

---

# Base classes to use in examples

```python
class Animal: ...
class Dog(Animal): ...
class Poodle(Dog): ...
```

We’ll assume `Dog <: Animal` and `Poodle <: Dog`.

---

## 1) Covariance — “producer” (like `out T` in .NET)

**.NET intuition:** `IProducer<Dog>` can be used where `IProducer<Animal>` is expected.

**Python:**

```python
from typing import Generic, TypeVar

T_co = TypeVar("T_co", covariant=True)

class Producer(Generic[T_co]):
    def __init__(self, value: T_co):
        self._value = value
    def get(self) -> T_co:
        return self._value

def use_animal_producer(p: Producer[Animal]) -> None:
    a = p.get()  # OK: typed as Animal

dog_prod: Producer[Dog] = Producer(Dog())
use_animal_producer(dog_prod)   # ✅ Accepted by type checkers (covariant)
```

Why safe: a thing that **produces Dogs** also produces Animals (since Dogs are Animals).
PEP 484 explicitly supports `TypeVar(covariant=True)` for this pattern. ([Python Enhancement Proposals (PEPs)][1])

---

## 2) Contravariance — “consumer” (like `in T` in .NET)

**.NET intuition:** `IConsumer<Animal>` can be used where `IConsumer<Dog>` is expected (it accepts anything that a Dog consumer would get).

**Python:**

```python
from typing import Generic, TypeVar

T_contra = TypeVar("T_contra", contravariant=True)

class Consumer(Generic[T_contra]):
    def put(self, x: T_contra) -> None:
        # do something with x
        pass

def needs_dog_consumer(c: Consumer[Dog]) -> None:
    c.put(Dog())      # must accept Dog

animal_consumer: Consumer[Animal] = Consumer()
needs_dog_consumer(animal_consumer)  # ✅ Accepted (contravariant)
```

Why safe: a thing that **consumes Animals** can certainly consume a **Dog** (a specific Animal).
PEP 484 + mypy docs cover contravariant `TypeVar`. ([Python Enhancement Proposals (PEPs)][1])

---

## 3) Invariance — “read/write box” (default in both worlds)

**.NET intuition:** a mutable `Box<Dog>` is **not** a `Box<Animal>` because you could put a `Cat` into it.

**Python:**

```python
from typing import Generic, TypeVar

T = TypeVar("T")  # invariant

class Box(Generic[T]):
    def __init__(self, value: T):
        self._value = value
    def get(self) -> T:
        return self._value
    def put(self, x: T) -> None:
        self._value = x

def use_animal_box(b: Box[Animal]) -> None:
    b.put(Animal())

dog_box: Box[Dog] = Box(Dog())
# use_animal_box(dog_box)  # ❌ Type checker error: Box is invariant
```

Why: `T` appears in **both** input and output positions → must be **invariant**.
This matches .NET’s default: classes are invariant unless declared otherwise. ([mypy.readthedocs.io][2])

---

## 4) How this maps to your `Stepper<T>` idea

**.NET version you’d write:**

```csharp
public interface IStepper<out T> {
    T Step(int stepIndex);
}
```

**Python version (covariant result):**

```python
from typing import Generic, Protocol, TypeVar

T_co = TypeVar("T_co", covariant=True)

class Stepper(Protocol[T_co]):
    def advance_simulation_by_one_step(self, step: int) -> T_co: ...
```

* Because `T_co` appears **only in the return type**, `Stepper[T_co]` is **covariant**.
* That means a `Stepper[DogState]` can be used where a `Stepper[AnimalState]` is expected—exactly like `IStepper<out T>` in C#.
* If you later add a method that **accepts** a `T` (input), variance rules change; you’d typically keep it invariant or split interfaces into “reads” (covariant) and “writes” (contravariant) just like in .NET. ([Python Enhancement Proposals (PEPs)][1])

---

## 5) A quick “all three in one” example

```python
from typing import Generic, TypeVar, Protocol

# Covariant payload for read-only stream (like IEnumerable<out T> in .NET)
T_co = TypeVar("T_co", covariant=True)
class ReadOnlyStream(Generic[T_co]):
    def __init__(self, value: T_co): self._v = value
    def read(self) -> T_co: return self._v

# Contravariant sink (like IComparer<in T>, or an action accepting T)
T_contra = TypeVar("T_contra", contravariant=True)
class Sink(Generic[T_contra]):
    def write(self, x: T_contra) -> None: pass

# Invariant store (read + write)
T = TypeVar("T")
class Store(Generic[T]):
    def __init__(self, v: T): self._v = v
    def read(self) -> T: return self._v
    def write(self, x: T) -> None: self._v = x
```

Assignments/type-checked calls will mirror the same acceptance/rejections as in .NET.

---

## Key differences vs .NET to keep in mind

1. **Where you declare variance**

   * **C#**: on interfaces/delegates (`out`/`in`).
   * **Python**: on the **TypeVar** (`covariant=True` / `contravariant=True`). You must also **use `T` consistently**: only in returns (covariant) or only in params (contravariant). If both, make it invariant. ([Python Enhancement Proposals (PEPs)][1])

2. **Who enforces it**

   * **C#**: compiler + runtime (reified generics).
   * **Python**: **static** tools (mypy/pyright). At runtime, annotations are mostly ignored; it’s duck typing. ([Python documentation][3])

3. **Interfaces vs Protocols**

   * **C#**: nominal interfaces.
   * **Python**: use **`Protocol`** to get interface-like **structural** typing (static duck typing). Your concrete classes don’t need to inherit from the protocol; they just need to match its shape. ([Python Enhancement Proposals (PEPs)][4])

---

If you want, I can turn your `BasiliskSimulation` into a `Stepper[LVLHState]` and also show a second class `Stepper[InertialState]`, then a single function that accepts any `Stepper[T]`—exactly like an `IStepper<out T>`-based design in C#.

[1]: https://peps.python.org/pep-0484/?utm_source=chatgpt.com "PEP 484 – Type Hints | peps.python.org"
[2]: https://mypy.readthedocs.io/en/stable/generics.html?utm_source=chatgpt.com "Generics - mypy 1.18.1 documentation"
[3]: https://docs.python.org/3/library/typing.html?utm_source=chatgpt.com "typing — Support for type hints"
[4]: https://peps.python.org/pep-0544/?utm_source=chatgpt.com "PEP 544 – Protocols: Structural subtyping (static duck typing)"
