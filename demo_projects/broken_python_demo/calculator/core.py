class Calculator:
    """A standard calculator class with basic arithmetic operations."""

    def add(self, a: float, b: float) -> float:
        return a + b

    def subtract(self, a: float, b: float) -> float:
        return a - b

    def multiply(self, a: float, b: float) -> float:
        return a * b

    def divide(self, a: float, b: float) -> float:
        # BUG: Second argument zero is not checked, raising an unhandled ZeroDivisionError
        return a / b
