"""
Action executor for rule engine
Executes actions when rules fire (set_fact, sum_into, cap_and_add, etc.)
"""
from typing import Dict, Any, List
from decimal import Decimal


def execute_set_fact(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Set a fact value (for chaining or flags)
    Example: {"type": "set_fact", "field": "is_senior_citizen", "value": true}
    
    Used for:
    - Setting derived boolean flags
    - Creating intermediate values for rule chaining
    """
    field = action["field"]
    value = action["value"]
    result[field] = value  # Store in result, not facts
    result["_trace"].append(f"Set {field} = {value}")


def execute_sum_into(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Sum multiple source fields into a target field
    Example: {"type": "sum_into", "sources": ["epf", "ppf", "lic"], "target": "total_80c"}
    
    Used for:
    - Aggregating deduction components
    - Computing gross income from components
    """
    sources = action["sources"]
    target = action["target"]
    
    total = Decimal(0)
    for source in sources:
        value = facts.get(source, 0)
        if value:
            total += Decimal(str(value))
    
    result[target] = total
    result["_trace"].append(f"Summed {sources} → {target} = {total}")


def execute_cap_and_add(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Cap a value at a maximum and add to target
    Example: {"type": "cap_and_add", "source": "total_80c", "cap": 150000, "target": "total_deductions"}
    
    Used for:
    - Applying deduction limits (80C capped at ₹1.5L)
    - Section-wise caps before aggregation
    """
    source = action["source"]
    cap = Decimal(str(action["cap"]))
    target = action["target"]
    
    # CRITICAL FIX: Read from facts first, fallback to result (for computed values like total_80c)
    source_value = Decimal(str(facts.get(source, result.get(source, 0))))
    capped_value = min(source_value, cap)
    
    # Add to existing target value
    current_target = result.get(target, Decimal(0))
    result[target] = Decimal(str(current_target)) + capped_value
    
    result["_trace"].append(
        f"Capped {source} ({source_value}) at {cap} → added {capped_value} to {target}"
    )


def execute_compute_hra_exemption(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Special action: HRA exemption calculation (3-part formula)
    Least of:
    1. Actual HRA received
    2. 50% of basic (metro) or 40% (non-metro)
    3. Rent paid - 10% of basic salary
    
    Example: {"type": "compute_hra_exemption", "target": "hra_exempt"}
    """
    hra_received = Decimal(str(facts.get("hra_received", 0)))
    basic_salary = Decimal(str(facts.get("basic_salary", 0)))
    rent_paid = Decimal(str(facts.get("rent_paid", 0)))
    is_metro = facts.get("is_metro_city", False)
    
    if hra_received == 0 or rent_paid == 0:
        result[action["target"]] = Decimal(0)
        return
    
    # Part 1: Actual HRA
    part1 = hra_received
    
    # Part 2: 50% or 40% of basic
    part2 = basic_salary * Decimal("0.5" if is_metro else "0.4")
    
    # Part 3: Rent - 10% of basic
    part3 = rent_paid - (basic_salary * Decimal("0.1"))
    part3 = max(part3, Decimal(0))  # Cannot be negative
    
    # Least of three
    hra_exempt = min(part1, part2, part3)
    result[action["target"]] = hra_exempt
    result["_trace"].append(
        f"HRA exemption: min({part1}, {part2}, {part3}) = {hra_exempt}"
    )


def execute_compute_80d_limit(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Special action: 80D limit calculation (age-based)
    Self/family: ₹25k or ₹50k (if senior)
    Parents: ₹25k or ₹50k (if senior)
    
    Example: {"type": "compute_80d_limit", "target": "total_80d"}
    """
    # Self/family
    self_premium = Decimal(str(facts.get("health_insurance_self", 0)))
    self_age = facts.get("age", 0)
    self_limit = Decimal("50000") if self_age >= 60 else Decimal("25000")
    self_allowed = min(self_premium, self_limit)
    
    # Parents
    parents_premium = Decimal(str(facts.get("health_insurance_parents", 0)))
    parents_age = facts.get("parents_age", 0)
    parents_limit = Decimal("50000") if parents_age >= 60 else Decimal("25000")
    parents_allowed = min(parents_premium, parents_limit)
    
    total_80d = self_allowed + parents_allowed
    result[action["target"]] = total_80d
    result["_trace"].append(
        f"80D: Self {self_allowed} (limit {self_limit}) + Parents {parents_allowed} (limit {parents_limit}) = {total_80d}"
    )


def execute_compute_80gg_exemption(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Special action: 80GG exemption calculation (for those without HRA)
    Least of:
    1. ₹5,000 per month (₹60k per year)
    2. 25% of adjusted total income
    3. Rent paid - 10% of adjusted total income
    
    Example: {"type": "compute_80gg_exemption", "target": "deduction_80gg"}
    """
    rent_paid = Decimal(str(facts.get("rent_paid", 0)))
    total_income = Decimal(str(facts.get("gross_total_income", 0)))
    
    if rent_paid == 0:
        result[action["target"]] = Decimal(0)
        return
    
    # Part 1: ₹5k per month = ₹60k per year
    part1 = Decimal("60000")
    
    # Part 2: 25% of adjusted total income
    part2 = total_income * Decimal("0.25")
    
    # Part 3: Rent paid - 10% of adjusted total income
    part3 = rent_paid - (total_income * Decimal("0.1"))
    part3 = max(part3, Decimal(0))
    
    # Least of three
    gg_exemption = min(part1, part2, part3)
    result[action["target"]] = gg_exemption
    result["_trace"].append(
        f"80GG exemption: min({part1}, {part2}, {part3}) = {gg_exemption}"
    )


def execute_add_tag(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Add a tag to the audit trail (for tracking which rules fired)
    Example: {"type": "add_tag", "tag": "senior_citizen_benefits"}
    """
    tag = action["tag"]
    if "_tags" not in result:
        result["_tags"] = []
    result["_tags"].append(tag)


def execute_compute_80ccd2(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Special action: 80CCD(2) employer NPS contribution
    Capped at 10% of salary (14% for govt employees)
    
    Example: {"type": "compute_80ccd2", "target": "deduction_80ccd2"}
    """
    employer_nps = Decimal(str(facts.get("employer_nps", 0)))
    basic_salary = Decimal(str(facts.get("basic_salary", 0)))
    gross_salary = Decimal(str(facts.get("gross_salary", 0)))
    
    # Use basic salary if available, else 40% of gross as approximation
    salary_for_calc = basic_salary if basic_salary > 0 else (gross_salary * Decimal("0.4"))
    
    # 10% cap (14% for govt, but simplified to 10% for now)
    cap = salary_for_calc * Decimal("0.10")
    
    allowed = min(employer_nps, cap)
    result[action["target"]] = allowed
    result["_trace"].append(
        f"80CCD(2): Employer NPS {employer_nps} capped at 10% of {salary_for_calc} = {allowed}"
    )


def execute_multiply_and_add(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Multiply a source value by a factor and add to target
    Used for partial deductions (e.g., 50% of donations)
    
    Example: {"type": "multiply_and_add", "source": "donation", "multiplier": 0.5, "target": "deduction_80g"}
    """
    source = action["source"]
    multiplier = Decimal(str(action["multiplier"]))
    target = action["target"]
    
    source_value = Decimal(str(facts.get(source, 0)))
    computed_value = source_value * multiplier
    
    # Add to existing target
    current_target = result.get(target, Decimal(0))
    result[target] = Decimal(str(current_target)) + computed_value
    
    result["_trace"].append(
        f"Multiplied {source} ({source_value}) by {multiplier} → added {computed_value} to {target}"
    )


def execute_compute_house_property_income(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Compute income from house property
    For let-out: Rent - Municipal tax - 30% standard deduction - Interest
    For self-occupied: -Interest (loss), capped at -₹2L as per Sec 24(b)
    
    CRITICAL: Allows negative income (losses) up to -₹2,00,000
    
    Example: {"type": "compute_house_property_income", "target": "income_from_house_property"}
    """
    annual_rent = Decimal(str(facts.get("annual_rent_received", 0)))
    property_tax = Decimal(str(facts.get("property_tax_paid", 0)))
    home_loan_interest = Decimal(str(facts.get("home_loan_interest", 0)))
    
    # Determine if self-occupied: if rent is 0, treat as self-occupied
    is_self_occupied = (annual_rent == 0)
    
    if is_self_occupied:
        # Self-occupied: Only loss from interest, capped at ₹2L
        income = -min(home_loan_interest, Decimal("200000"))
    else:
        # Let-out property
        nav = annual_rent - property_tax
        nav = max(nav, Decimal(0))  # NAV cannot be negative
        standard_deduction = nav * Decimal("0.30")
        income = nav - standard_deduction - home_loan_interest
        
        # Cap loss at ₹2,00,000 for let-out property too (Sec 71B)
        if income < 0:
            income = max(income, Decimal("-200000"))
    
    result[action["target"]] = income
    result["_trace"].append(
        f"House Property: Rent {annual_rent} - Tax {property_tax} - 30% std deduction - Interest {home_loan_interest} = {income}"
    )


def execute_subtract(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Subtract subtrahend from minuend and store in target
    Used for computing taxable income (GTI - deductions)
    
    Example: {"type": "subtract", "minuend": "gti", "subtrahend": "deductions", "target": "taxable_income"}
    """
    minuend = Decimal(str(facts.get(action["minuend"], 0)))
    subtrahend = Decimal(str(facts.get(action["subtrahend"], 0)))
    target = action["target"]
    
    result_value = minuend - subtrahend
    result_value = max(result_value, Decimal(0))  # Cannot be negative
    
    result[target] = result_value
    result["_trace"].append(
        f"{action['minuend']} ({minuend}) - {action['subtrahend']} ({subtrahend}) = {result_value}"
    )


# Action executor registry
ACTION_EXECUTORS = {
    "set_fact": execute_set_fact,
    "sum_into": execute_sum_into,
    "cap_and_add": execute_cap_and_add,
    "compute_hra_exemption": execute_compute_hra_exemption,
    "compute_80d_limit": execute_compute_80d_limit,
    "compute_80gg_exemption": execute_compute_80gg_exemption,
    "compute_80ccd2": execute_compute_80ccd2,
    "multiply_and_add": execute_multiply_and_add,
    "compute_house_property_income": execute_compute_house_property_income,
    "subtract": execute_subtract,
    "add_tag": execute_add_tag,
}


def execute_action(action: Dict, facts: Dict[str, Any], result: Dict) -> None:
    """
    Route action to appropriate executor
    Raises ValueError if action type not supported
    """
    action_type = action.get("type")
    if action_type not in ACTION_EXECUTORS:
        raise ValueError(f"Unsupported action type: {action_type}")
    
    executor = ACTION_EXECUTORS[action_type]
    executor(action, facts, result)
