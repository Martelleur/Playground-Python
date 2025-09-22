from typing import Generic, TypeVar

T_co = TypeVar("T_co", covariant=True)


class Animal:
    def make_sound(self):
        print("Animal sound")

class Dog(Animal):
    def make_sound(self):
        print("bark")

class Poodle(Dog):
    def make_sound(self):
        print("high bark")

class Producer(Generic[T_co]):
    def __init__(self, value: T_co):
        self._value = value
    def get(self) -> T_co:
        return self._value

def use_animal_producer(p: Producer[Dog]) -> None:
    a = p.get()  # OK: typed as Animal
    a.make_sound()

def run_covariance():
    print("\nrun_contravariant")
    dog_prod: Producer[Dog] = Producer(Dog())
    use_animal_producer(dog_prod)   # Accepted by type checkers (covariant)

    poodle_prod: Producer[Poodle] = Producer(Poodle())
    use_animal_producer(poodle_prod)   # Accepted by type checkers (covariant)

    animal_prod: Producer[Animal] = Producer(Animal())
    use_animal_producer(animal_prod)   # NOT Accepted by type checkers (covariant)