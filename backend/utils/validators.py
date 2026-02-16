"""
Validation utilities for income data
Ensures data quality and catches common input errors
"""
from decimal import Decimal
from typing import Tuple, List, Dict


def validate_salary_components(salary_data: dict) -> Tuple[bool, List[str]]:
    """
    Validate salary income components
    Returns: (is_valid, list_of_errors)
    """
    errors = []
    
    # Basic salary should typically be the largest component
    basic = salary_data.get('basic_salary', 0)
    gross = salary_data.get('gross_salary', 0)
    
    if basic > gross:
        errors.append("Basic salary cannot exceed gross salary")
    
    # HRA typically shouldn't exceed 50% of basic (rough validation)
    hra = salary_data.get('hra_received', 0)
    if basic > 0 and hra > basic * 0.6:
        errors.append("HRA seems unusually high - please verify")
    
    # Gross salary should be positive if any component is filled
    if gross <= 0 and any(v > 0 for k, v in salary_data.items() if k != 'professional_tax_paid'):
        errors.append("Gross salary must be positive when components are provided")
    
    return (len(errors) == 0, errors)


def validate_house_property(property_data: dict) -> Tuple[bool, List[str]]:
    """
    Validate house property income
    """
    errors = []
    
    is_self_occupied = property_data.get('is_self_occupied', True)
    rent = property_data.get('annual_rent_received', 0)
    
    # If self-occupied, rent should be zero
    if is_self_occupied and rent > 0:
        errors.append("Self-occupied property should not have rental income")
    
    # If not self-occupied, rent should be positive
    if not is_self_occupied and rent <= 0:
        errors.append("Let-out property must have rental income")
    
    return (len(errors) == 0, errors)


def validate_capital_gains(capital_gains_data: dict) -> Tuple[bool, List[str]]:
    """
    Validate capital gains
    """
    errors = []
    
    # All capital gains should be non-negative (losses handled separately)
    for key, value in capital_gains_data.items():
        if isinstance(value, (int, float, Decimal)) and value < 0:
            errors.append(f"{key} cannot be negative")
    
    return (len(errors) == 0, errors)


def validate_total_income(income_data: Dict) -> Tuple[bool, List[str]]:
    """
    High-level validation of complete income data
    """
    errors = []
    
    gross_total = income_data.get('gross_total_income', 0)
    
    # Warn if income is zero (might be an error)
    if gross_total == 0:
        errors.append("Warning: Total income is zero - ensure all fields are filled correctly")
    
    # Warn if income seems unusually low for a salaried person
    if 0 < gross_total < 100000:
        errors.append("Warning: Income seems unusually low - please verify")
    
    # Reasonable upper limit check (basic sanity)
    if gross_total > 1000000000:  # 100 crore
        errors.append("Income exceeds reasonable limits - please verify")
    
    return (len(errors) == 0, errors)


def format_currency(amount: Decimal) -> str:
    """
    Format currency in Indian style
    Example: 1234567 -> ₹12,34,567
    """
    amount_str = f"{float(amount):,.2f}"
    # Simple Indian formatting (proper implementation would use locale)
    return f"₹{amount_str}"


def parse_currency_input(input_str: str) -> Decimal:
    """
    Parse user input with currency symbols and commas
    Example: "₹12,34,567" -> 1234567
    """
    # Remove common currency symbols and commas
    cleaned = input_str.replace('₹', '').replace(',', '').replace(' ', '')
    
    try:
        return Decimal(cleaned)
    except:
        raise ValueError(f"Invalid currency format: {input_str}")
