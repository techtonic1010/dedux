"""
Rule loader - loads and caches JSON/YAML rule definitions
Supports loading rules by financial year
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from functools import lru_cache


# Cache directory for rule files
RULES_DIR = Path(__file__).parent.parent / "config"


@lru_cache(maxsize=10)
def load_rules(regime: str, financial_year: str) -> List[Dict]:
    """
    Load rules from JSON file
    Results are cached for performance
    
    Args:
        regime: "old" or "new"
        financial_year: "2025", "2026", etc.
    
    Returns:
        List of rule dictionaries
    
    File naming convention:
    - old_regime_2025.json
    - new_regime_2025.json
    """
    filename = f"{regime}_regime_{financial_year}.json"
    filepath = RULES_DIR / filename
    
    if not filepath.exists():
        raise FileNotFoundError(f"Rule file not found: {filepath}")
    
    with open(filepath, 'r') as f:
        data = json.load(f)
    
    rules = data.get("rules", [])
    
    # Validate basic rule structure
    for rule in rules:
        if "id" not in rule:
            raise ValueError(f"Rule missing 'id' field: {rule}")
        if "priority" not in rule:
            raise ValueError(f"Rule {rule['id']} missing 'priority' field")
        if "actions" not in rule:
            raise ValueError(f"Rule {rule['id']} missing 'actions' field")
    
    return rules


def load_constants(financial_year: str) -> Dict:
    """
    Load tax constants (limits, exemptions, thresholds)
    
    Args:
        financial_year: "2025", "2026", etc.
    
    Returns:
        Dictionary of constants
    """
    filename = f"constants_{financial_year}.json"
    filepath = RULES_DIR / filename
    
    if not filepath.exists():
        # Return default constants if file not found
        return get_default_constants()
    
    with open(filepath, 'r') as f:
        return json.load(f)


def get_default_constants() -> Dict:
    """
    Default tax constants (FY 2024-25 / AY 2025-26)
    Used as fallback
    """
    return {
        "80c_limit": 150000,
        "80ccd1b_limit": 50000,
        "80d_self_limit": 25000,
        "80d_self_senior_limit": 50000,
        "80d_parents_limit": 25000,
        "80d_parents_senior_limit": 50000,
        "80tta_limit": 10000,
        "80ttb_limit": 50000,
        "section_24b_limit": 200000,
        "standard_deduction": 50000,
        "senior_citizen_age": 60,
        "super_senior_citizen_age": 80,
    }


def clear_cache():
    """Clear the rule cache (useful for testing or reloading)"""
    load_rules.cache_clear()
