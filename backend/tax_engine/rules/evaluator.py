"""
Condition evaluator for rule engine
Handles atomic conditions and composite conditions (all/any/not)
"""
from typing import Dict, Any, List
from .operators import get_operator


def eval_atomic_condition(condition: Dict, facts: Dict[str, Any]) -> bool:
    """
    Evaluate a single atomic condition
    Format: {"field": "age", "op": ">=", "value": 60}
    
    Args:
        condition: Dict with field, op, value
        facts: Current fact dictionary
    
    Returns:
        True if condition passes, False otherwise
    """
    field = condition.get("field")
    op_str = condition.get("op")
    expected_value = condition.get("value")
    
    # Get actual value from facts
    actual_value = facts.get(field)
    
    # Get operator function
    operator_func = get_operator(op_str)
    
    # Evaluate
    return operator_func(actual_value, expected_value)


def eval_condition(condition: Dict, facts: Dict[str, Any]) -> bool:
    """
    Recursively evaluate conditions (supports all/any/not nesting)
    
    Condition types:
    1. Atomic: {"field": "x", "op": "==", "value": 10}
    2. ALL: {"all": [cond1, cond2, ...]} → all must pass
    3. ANY: {"any": [cond1, cond2, ...]} → at least one must pass
    4. NOT: {"not": {...}} → inverts the inner condition
    
    Args:
        condition: Condition specification
        facts: Current fact dictionary
    
    Returns:
        True if condition evaluates to true, False otherwise
    """
    # Composite: ALL
    if "all" in condition:
        sub_conditions = condition["all"]
        return all(eval_condition(c, facts) for c in sub_conditions)
    
    # Composite: ANY
    if "any" in condition:
        sub_conditions = condition["any"]
        return any(eval_condition(c, facts) for c in sub_conditions)
    
    # Composite: NOT
    if "not" in condition:
        inner_condition = condition["not"]
        return not eval_condition(inner_condition, facts)
    
    # Atomic condition
    return eval_atomic_condition(condition, facts)


def explain_condition(condition: Dict, facts: Dict[str, Any], depth: int = 0) -> List[str]:
    """
    Generate human-readable explanation of condition evaluation
    Used for debugging and audit trails
    
    Returns list of explanation strings
    """
    indent = "  " * depth
    explanations = []
    
    if "all" in condition:
        explanations.append(f"{indent}ALL of:")
        for sub in condition["all"]:
            explanations.extend(explain_condition(sub, facts, depth + 1))
    elif "any" in condition:
        explanations.append(f"{indent}ANY of:")
        for sub in condition["any"]:
            explanations.extend(explain_condition(sub, facts, depth + 1))
    elif "not" in condition:
        explanations.append(f"{indent}NOT:")
        explanations.extend(explain_condition(condition["not"], facts, depth + 1))
    else:
        # Atomic
        field = condition.get("field")
        op = condition.get("op")
        value = condition.get("value")
        actual = facts.get(field)
        result = eval_atomic_condition(condition, facts)
        status = "✓" if result else "✗"
        explanations.append(f"{indent}{status} {field} {op} {value} (actual: {actual})")
    
    return explanations
