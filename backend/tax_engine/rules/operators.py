"""
Operator mapping for rule conditions
Maps string operators to safe Python functions (NO eval())
"""
from typing import Any, Callable, Dict


# Safe operator implementations
def op_equal(a: Any, b: Any) -> bool:
    """Equality check"""
    return a == b


def op_not_equal(a: Any, b: Any) -> bool:
    """Inequality check"""
    return a != b


def op_greater(a: Any, b: Any) -> bool:
    """Greater than"""
    if a is None:
        return False
    return a > b


def op_greater_equal(a: Any, b: Any) -> bool:
    """Greater than or equal"""
    if a is None:
        return False
    return a >= b


def op_less(a: Any, b: Any) -> bool:
    """Less than"""
    if a is None:
        return False
    return a < b


def op_less_equal(a: Any, b: Any) -> bool:
    """Less than or equal"""
    if a is None:
        return False
    return a <= b


def op_in(a: Any, b: list) -> bool:
    """Membership check"""
    return a in b


def op_not_in(a: Any, b: list) -> bool:
    """Negative membership check"""
    return a not in b


def op_exists(a: Any, b: Any = None) -> bool:
    """Check if value exists (not None and not empty)"""
    return a is not None and a != "" and a != 0


# Operator registry - maps string operators to functions
OPERATORS: Dict[str, Callable] = {
    "==": op_equal,
    "!=": op_not_equal,
    ">": op_greater,
    ">=": op_greater_equal,
    "<": op_less,
    "<=": op_less_equal,
    "in": op_in,
    "not_in": op_not_in,
    "exists": op_exists,
}


def get_operator(op_str: str) -> Callable:
    """
    Retrieve operator function by string name
    Raises ValueError if operator not supported
    """
    if op_str not in OPERATORS:
        raise ValueError(f"Unsupported operator: {op_str}")
    return OPERATORS[op_str]
