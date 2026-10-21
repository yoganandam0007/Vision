import pytest
from calculator.core import Calculator

def test_addition():
    calc = Calculator()
    assert calc.add(2, 3) == 5

def test_division_normal():
    calc = Calculator()
    assert calc.divide(10, 2) == 5.0

def test_division_by_zero_handling():
    calc = Calculator()
    # Expected behavior: raises ValueError with message 'Cannot divide by zero'
    with pytest.raises(ValueError, match="Cannot divide by zero"):
        calc.divide(10, 0)
