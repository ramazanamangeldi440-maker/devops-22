import runpy
import pytest

from src.app import add, subtract, multiply, divide


def test_add():
    assert add(10, 5) == 15


def test_subtract():
    assert subtract(10, 5) == 5


def test_multiply():
    assert multiply(10, 5) == 50


def test_divide():
    assert divide(10, 5) == 2


def test_divide_by_zero():
    with pytest.raises(ValueError):
        divide(10, 0)
def test_main(capsys):
    runpy.run_path("src/app.py", run_name="__main__")

    output = capsys.readouterr().out

    assert "DevOps-22 Calculator" in output
    assert "Addition: 15" in output
    assert "Subtraction: 5" in output
    assert "Multiplication: 50" in output
    assert "Division: 2.0" in output