# Deterministic Strategy Mapping

## Overview
Base questions now use **rule-based deterministic mapping** instead of ML scoring. When a user answers YES to a base question, the listed strategies are automatically enabled for adaptive questioning.

## Architecture Change
**OLD FLOW (ML-based)**:
1. Collect base questions → 2. ML score all 17 strategies → 3. Filter top 7 → 4. Adaptive questions → 5. Re-score → 6. Recommend top 4

**NEW FLOW (Rule-based pre-filtering)**:
1. Collect base questions → 2. **Deterministic mapping** → 3. Enable N strategies → 4. Adaptive questions → 5. ML score enabled strategies → 6. Recommend top 4

## Base Question → Strategy Mappings

### 1. Equity Investments
**Question**: Do you have equity investments (stocks/mutual funds)?  
**Enabled Strategies**:
- `ltcg_optimization` - LTCG Tax Harvesting
- `setoff_capital_losses` - Capital Loss Set-off Strategy
- `reinvest_ppf_80c` - PPF Reinvestment Strategy (80C)

### 2. Charitable Donations
**Question**: Did you make any charitable donations this year?  
**Enabled Strategies**:
- `donation_80g` - 80G Donation Optimization
- `political_donation_80ggc` - Political Donation (80GGC)

### 3. Adult Children
**Question**: Do you have adult children (age 18+)?  
**Enabled Strategies**:
- `gift_children` - Gift to Adult Children
- `parent_investment_routing` - Parent Investment Routing

### 4. Parents Alive
**Question**: Are your parents alive?  
**Enabled Strategies**:
- `senior_parent_insurance` - Senior Parent Medical Insurance (80D)
- `parent_investment_routing` - Parent Investment Routing
- `rent_to_parents` - Rent to Parents Strategy

### 5. Parents' Income
**Question**: What is their approximate annual income?  
**Trigger**: Value > 0 (not "No income")  
**Enabled Strategies**:
- `parent_investment_routing` - Parent Investment Routing
- `gift_children` - Gift to Adult Children
- `rent_to_parents` - Rent to Parents Strategy

### 6. Married
**Question**: Are you married?  
**Enabled Strategies**:
- `joint_ownership` - Joint Property Ownership Strategy
- `huf_creation` - HUF Creation & Tax Savings

### 7. Spouse Income
**Question**: Does your spouse have taxable income?  
**Conditional**: Only if married  
**Enabled Strategies**:
- `joint_ownership` - Joint Property Ownership Strategy
- `huf_creation` - HUF Creation & Tax Savings

### 8. House Ownership
**Question**: Do you own a house?  
**Enabled Strategies**:
- `joint_ownership` - Joint Property Ownership Strategy
- `interest_parents_24b` - Interest Deduction on Self-Occupied Property (24b)
- `rent_to_parents` - Rent to Parents Strategy

### 9. Home Loan
**Question**: Do you have a home loan?  
**Enabled Strategies**:
- `interest_parents_24b` - Interest Deduction on Self-Occupied Property (24b)
- `joint_ownership` - Joint Property Ownership Strategy

### 10. Senior Citizen
**Question**: Are you 60 years or older?  
**Enabled Strategies**:
- `senior_parent_insurance` - Senior Parent Medical Insurance (80D)

### 11. Health Issues
**Question**: Do you or your dependents have disabilities/health conditions?  
**Enabled Strategies**:
- `senior_parent_insurance` - Senior Parent Medical Insurance (80D)

### 12. Business Income
**Question**: Do you have business or freelance income?  
**Enabled Strategies**:
- `salary_flexi` - Salary Restructuring (Flexi-Pay)

### 13. Rental Income
**Question**: Do you have rental income from property?  
**Enabled Strategies**:
- `joint_ownership` - Joint Property Ownership Strategy
- `setoff_capital_losses` - Capital Loss Set-off Strategy
- `rent_to_parents` - Rent to Parents Strategy

### 14. Education Loan
**Question**: Do you have an education loan?  
**Enabled Strategies**: None (80E is statutory, no optimization needed)

### 15. Salaried Employee
**Question**: Are you a salaried employee?  
**Enabled Strategies**:
- `nps_80ccd1b_extra` - NPS Additional Deduction (80CCD(1B))
- `lta_exemption` - Leave Travel Allowance (LTA)
- `leave_encashment` - Leave Encashment Optimization
- `salary_flexi` - Salary Restructuring (Flexi-Pay)

### 16. Extended Family
**Question**: Do you have close family relationships (siblings, in-laws, etc.)?  
**Enabled Strategies**:
- `loan_relatives` - Loan to Relatives Strategy

## Implementation Details

### Backend Changes
**File**: `backend/advisory/base_questions.json`
- Added `enabled_strategies` array to each question
- Strategies are enabled when answer is:
  - Boolean: `true`
  - Range: `value > 0`
  - Text/Number: non-empty/non-zero

**File**: `backend/api/strategies.py`
- Replaced ML scoring logic with deterministic mapping
- Endpoint: `POST /api/strategies/filter`
- Returns list of enabled strategies (no scores at this stage)

### Frontend Compatibility
**No changes needed** - frontend still receives:
```json
{
  "top_strategies": [
    {"strategy_id": "ltcg_optimization", "strategy_name": "...", "rank": 1},
    ...
  ]
}
```

### ML Scoring Timeline
- **Phase 1 (Base Questions)**: Deterministic mapping only
- **Phase 2 (After Adaptive Questions)**: ML scoring with full feature set
- XGBoost models remain in `backend/extraction/models/` for Phase 2 scoring

## Benefits
1. **Fixes Feature Mismatch**: Base questions no longer need strategy-specific features
2. **Faster Response**: No ML model loading for initial filtering (~3-5s saved)
3. **More Relevant Questions**: Users only answer questions for applicable strategies
4. **Better Predictions**: ML runs after collecting detailed features via adaptive questions
5. **Transparent Logic**: Users understand why strategies are suggested

## Testing
Test with different profiles:
```bash
# Profile 1: Salaried + Equity
curl -X POST http://127.0.0.1:8000/api/strategies/filter \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test", "equity_holdings": true, "salaried_employee": true}'

# Expected: ltcg_optimization, setoff_capital_losses, reinvest_ppf_80c, nps_80ccd1b_extra, lta_exemption, leave_encashment, salary_flexi
```

```bash
# Profile 2: Married + House + Parents
curl -X POST http://127.0.0.1:8000/api/strategies/filter \
  -H "Content-Type: application/json" \
  -d '{"user_id": "test", "married": true, "home_ownership": true, "parents_exist": true}'

# Expected: joint_ownership, huf_creation, interest_parents_24b, rent_to_parents, senior_parent_insurance, parent_investment_routing
```

## Strategy Coverage
All 17 strategies are mapped to at least one base question:
✅ ltcg_optimization  
✅ setoff_capital_losses  
✅ donation_80g  
✅ political_donation_80ggc  
✅ gift_children  
✅ parent_investment_routing  
✅ senior_parent_insurance  
✅ rent_to_parents  
✅ joint_ownership  
✅ huf_creation  
✅ interest_parents_24b  
✅ salary_flexi  
✅ nps_80ccd1b_extra  
✅ lta_exemption  
✅ leave_encashment  
✅ loan_relatives  
✅ reinvest_ppf_80c  
