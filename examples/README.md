# DEDUX Income Input Examples

## Using the Income Disclosure System

### Complete Income Input

The `sample_income_input.json` file shows a complete income disclosure example for a typical salaried individual.

**Income Breakdown:**
- **Salary**: ₹12,30,800 (basic + allowances + bonus + employer contributions)
- **House Property**: Income after deductions
- **Capital Gains**: ₹1,70,000 (STCG + LTCG)
- **Other Sources**: ₹58,000 (interest + dividends)

### API Usage

```bash
# Disclose complete income
curl -X POST http://localhost:8000/api/income/disclose \
  -H "Content-Type: application/json" \
  -d @sample_income_input.json

# Update only salary
curl -X POST http://localhost:8000/api/income/salary \
  -H "Content-Type: application/json" \
  -d '{
    "basic_salary": 600000,
    "hra_received": 240000,
    "special_allowance": 150000
  }'
```

### Python Usage

```python
from backend.models.income import TotalIncome, SalaryIncome

# Create salary income
salary = SalaryIncome(
    basic_salary=600000,
    hra_received=240000,
    special_allowance=150000
)

print(f"Gross Salary: ₹{salary.gross_salary}")

# Create complete income disclosure
income = TotalIncome(
    financial_year="2024-25",
    salary=salary
)

print(f"Gross Total Income: ₹{income.gross_total_income}")
print(income.get_income_breakdown())
```

### Validation

All inputs are validated:
- Non-negative values enforced
- Reasonable range checks
- Component relationships verified
- Format validation for financial year

### Next Steps

These income inputs will be used for:
1. **Deduction calculations** (80C, 80D, HRA, etc.)
2. **Tax regime comparison** (Old vs New)
3. **Optimization suggestions** (unused deduction limits)
4. **Final tax computation** (with all applicable rates)
