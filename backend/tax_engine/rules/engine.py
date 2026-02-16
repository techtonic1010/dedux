"""
Main rule engine - orchestrates rule evaluation and execution
Handles priority sorting, conflict resolution, and explainability
"""
from typing import Dict, Any, List, Optional
from decimal import Decimal
from .loader import load_rules, load_constants
from .evaluator import eval_condition, explain_condition
from .executor import execute_action


def flatten_input(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Flatten nested input structure to match rule expectations
    Converts nested JSON (salary.basic_salary) to flat keys (basic_salary)
    
    Also computes derived values like gross_salary
    """
    flat = {}
    
    # Flatten salary fields
    if "salary" in data and isinstance(data["salary"], dict):
        salary = data["salary"]
        for key, value in salary.items():
            flat[key] = value
        
        # Compute gross_salary
        flat["gross_salary"] = sum([
            salary.get("basic_salary", 0),
            salary.get("hra_received", 0),
            salary.get("special_allowance", 0),
            salary.get("transport_allowance", 0),
            salary.get("other_allowances", 0),
            salary.get("bonus", 0),
            salary.get("incentives", 0),
            salary.get("arrears", 0),
            salary.get("employer_epf", 0),
            salary.get("employer_nps", 0),
            salary.get("perquisites", 0)
        ])
    
    # Flatten deductions fields
    if "deductions" in data and isinstance(data["deductions"], dict):
        for key, value in data["deductions"].items():
            flat[key] = value
    
    # Flatten house_property fields
    if "house_property" in data and isinstance(data["house_property"], dict):
        for key, value in data["house_property"].items():
            flat[key] = value
    
    # Flatten capital_gains fields
    if "capital_gains" in data and isinstance(data["capital_gains"], dict):
        for key, value in data["capital_gains"].items():
            flat[key] = value
    
    # Flatten other_sources fields
    if "other_sources" in data and isinstance(data["other_sources"], dict):
        for key, value in data["other_sources"].items():
            flat[key] = value
    
    # Copy top-level fields (user_id, financial_year, age, etc.)
    for key, value in data.items():
        if key not in ["salary", "deductions", "house_property", "capital_gains", "other_sources"]:
            flat[key] = value
    
    return flat


def run_rules(
    facts: Dict[str, Any],
    regime: str = "old",
    financial_year: str = "2025",
    explain: bool = False
) -> Dict[str, Any]:
    """
    Main entry point: Run all rules against input facts
    
    CRITICAL BEHAVIOR:
    - Rules are sorted by priority (ascending)
    - Higher priority rules run LATER
    - Later rules OVERWRITE earlier values (conflict resolution)
    
    Args:
        facts: Input data (user's income, deductions claimed, etc.)
        regime: "old" or "new" tax regime
        financial_year: "2025", "2026", etc.
        explain: If True, includes detailed execution trace.
    
    Returns:
        Dictionary containing:
        - Derived/computed values (gross_total_income, total_deductions, etc.)
        - _explanation: List of rule executions (if explain=True)
        - _tags: List of rule IDs that fired
        - _trace: Detailed action trace
    
    Example:
        facts = {"basic_salary": 800000, "epf": 50000, ...}
        result = run_rules(facts, regime="old", explain=True)
        # result["total_80c"] = 150000 (capped)
        # result["_explanation"] = [...]
    """
    # Flatten nested input structure first
    flattened_facts = flatten_input(facts)
    
    # Load rules and constants
    rules = load_rules(regime, financial_year)
    constants = load_constants(financial_year)
    
    # Merge constants into facts (so rules can reference them)
    facts_with_constants = {**flattened_facts, **constants}
    
    # Result container - stores all computed values
    result: Dict[str, Any] = {
        "_trace": [],      # Action execution log
        "_tags": [],       # Rule IDs that fired
        "_explanation": [] # Human-readable explanation
    }
    
    # IMPORTANT: Copy key computed values from flattened facts into result
    # so they're available in the final output
    if "gross_salary" in flattened_facts:
        result["gross_salary"] = flattened_facts["gross_salary"]
    
    # Sort rules by priority (CRITICAL: ascending = lower runs first)
    sorted_rules = sorted(rules, key=lambda r: r.get("priority", 0))
    
    # Execute each rule
    for rule in sorted_rules:
        rule_id = rule["id"]
        conditions = rule.get("conditions")
        actions = rule.get("actions", [])
        
        # Check if rule should fire
        should_fire = True
        if conditions:
            should_fire = eval_condition(conditions, facts_with_constants)
        
        # Log explanation if requested
        if explain:
            explanation_entry = {
                "rule_id": rule_id,
                "priority": rule.get("priority", 0),
                "fired": should_fire
            }
            
            if conditions and explain:
                explanation_entry["conditions"] = explain_condition(
                    conditions, facts_with_constants
                )
            
            result["_explanation"].append(explanation_entry)
        
        # Execute actions if rule fired
        if should_fire:
            result["_tags"].append(rule_id)
            
            for action in actions:
                # Snapshot before values for audit
                before_snapshot = {}
                if explain and "target" in action:
                    target = action["target"]
                    before_snapshot[target] = result.get(target)
                
                # Execute the action
                execute_action(action, facts_with_constants, result)
                
                # Log after values
                if explain and before_snapshot:
                    target = action["target"]
                    after_value = result.get(target)
                    result["_explanation"][-1].setdefault("changes", []).append({
                        "field": target,
                        "before": before_snapshot.get(target),
                        "after": after_value
                    })
            
            # CRITICAL: Merge computed values back into facts so subsequent rules can see them
            facts_with_constants.update({k: v for k, v in result.items() if not k.startswith('_')})
    
    return result


def batch_run(
    facts_list: List[Dict[str, Any]],
    regime: str = "old",
    financial_year: str = "2025",
    explain: bool = False
) -> List[Dict[str, Any]]:
    """
    Run rules for multiple fact sets (batch processing)
    Useful for bulk tax calculations
    
    Args:
        facts_list: List of fact dictionaries
        regime, financial_year, explain: Same as run_rules
    
    Returns:
        List of result dictionaries
    """
    return [
        run_rules(facts, regime, financial_year, explain)
        for facts in facts_list
    ]


def compute_deductions(
    income_data: Dict[str, Any],
    deduction_claims: Dict[str, Any],
    regime: str = "old",
    financial_year: str = "2025"
) -> Dict[str, Any]:
    """
    High-level helper: Compute total deductions from income + claims
    
    This is the function your API endpoint will typically call
    
    Args:
        income_data: Income values (from TotalIncome model)
        deduction_claims: Deduction amounts claimed by user
        regime: "old" or "new"
        financial_year: "2025", etc.
    
    Returns:
        Dictionary with:
        - total_deductions: Total allowed deductions
        - deduction_breakdown: Section-wise breakdown
        - taxable_income: Gross Total Income - Total Deductions
    """
    # Merge income and deduction claims into facts
    facts = {**income_data, **deduction_claims}
    
    # Run rule engine
    result = run_rules(facts, regime, financial_year, explain=False)
    
    # Extract key values.
    gross_total_income = Decimal(str(income_data.get("gross_total_income", 0)))
    total_deductions = result.get("total_deductions", Decimal(0))
    taxable_income = gross_total_income - Decimal(str(total_deductions))
    
    return {
        "gross_total_income": gross_total_income,
        "total_deductions": total_deductions,
        "taxable_income": taxable_income,
        "deduction_breakdown": {
            "standard_deduction": result.get("standard_deduction_amount", 0),
            "section_80c": result.get("deduction_80c", 0),
            "section_80ccd1b": result.get("deduction_80ccd1b", 0),
            "section_80ccd2": result.get("deduction_80ccd2", 0),
            "section_80d": result.get("deduction_80d", 0),
            "section_80e": result.get("deduction_80e", 0),
            "section_80eea": result.get("deduction_80eea", 0),
            "section_80eeb": result.get("deduction_80eeb", 0),
            "section_80gg": result.get("deduction_80gg", 0),
            "section_24b": result.get("deduction_24b", 0),
            "hra_exemption": result.get("hra_exempt", 0),
            "other_deductions": result.get("other_deductions", 0),
        },
        "regime": regime,
        "financial_year": financial_year
    }
