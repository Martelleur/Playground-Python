from functools import wraps

def log_init(cls):
    original_init = cls.__init__

    @wraps(original_init)
    def __init__(self, *args, **kwargs):
        print(f"constructing {cls.__name__}{args, kwargs}")
        original_init(self, *args, **kwargs)
    cls.__init__ = __init__
    return cls


def run_class_decorators():
    ### Using it **with** `@`
    @log_init
    class User:
        def __init__(self, name: str, age: int = 0):
            self.name = name
            self.age = age

    u = User("Ana", age=3)  # same constructor signature as before


    ### Using it **without** `@`
    class Product:
        def __init__(self, sku: str, price: float):
            self.sku = sku
            self.price = price

    Product = log_init(Product)  # equivalent to putting @log_init above class Product
    p = Product("ABC-123", 9.99)