"""
Tax Rule Engine - Data-driven computation of deductions and income derivation

Main exports:
- run_rules: Execute all rules against input facts
- compute_deductions: High-level helper for deduction calculation
- load_rules: Load rules from JSON files
"""
from .engine import run_rules, compute_deductions, batch_run
from .loader import load_rules, load_constants, clear_cache

__all__ = [
    "run_rules",
    "compute_deductions",
    "batch_run",
    "load_rules",
    "load_constants",
    "clear_cache",
]
