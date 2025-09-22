from typing import Generic, TypeVar

T_contra = TypeVar("T_contra", contravariant=True)

class Animal:
    def make_sound(self):
        print("Animal sound")

class Dog(Animal):
    def make_sound(self):
        print("bark")

class Poodle(Dog):
    def make_sound(self):
        print("high bark")

class Consumer(Generic[T_contra]):
    def put(self, x: T_contra) -> None:
        # do something with x
        pass

def needs_dog_consumer(c: Consumer[Dog]) -> None:
    dog = Dog()
    c.put(dog)      # must accept Dog
    dog.make_sound()


def run_contravariant():
    print("\nrun_contravariant")
    animal_consumer: Consumer[Animal] = Consumer()
    needs_dog_consumer(animal_consumer)  # Accepted (contravariant)

    poodle_consumer: Consumer[Poodle] = Consumer()
    needs_dog_consumer(poodle_consumer)  # NOT Accepted (contravariant)