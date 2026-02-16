"""
FastAPI endpoints for tax deductions (Rule Engine - 43 deductions)
Handles Section 80C, 80D, 80G, house property, capital gains, etc.
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Dict, Optional, List
from decimal import Decimal


router = APIRouter(prefix="/api/deductions", tags=["Deductions"])


class DeductionInput(BaseModel):
    """Input model for all 43 deductions from rule engine"""
    user_id: str
    financial_year: str = Field(default="2024-25")
    age: int = Field(ge=0, le=120)
    
    # Section 80C (10 components)
    epf_employee: Decimal = Field(default=0, ge=0)
    ppf: Decimal = Field(default=0, ge=0)
    lic_premium: Decimal = Field(default=0, ge=0)
    elss: Decimal = Field(default=0, ge=0)
    nsc: Decimal = Field(default=0, ge=0)
    sukanya_samriddhi: Decimal = Field(default=0, ge=0)
    tuition_fees: Decimal = Field(default=0, ge=0)
    home_loan_principal: Decimal = Field(default=0, ge=0)
    pension_scheme: Decimal = Field(default=0, ge=0)
    nps_80c: Decimal = Field(default=0, ge=0)
    
    # Section 80CCD(1B) - NPS Extra
    nps_extra_80ccd1b: Decimal = Field(default=0, ge=0)
    
    # Section 80D - Health Insurance
    health_insurance_self: Decimal = Field(default=0, ge=0)
    health_insurance_parents: Decimal = Field(default=0, ge=0)
    preventive_health_checkup: Decimal = Field(default=0, ge=0)
    parents_senior_citizen: bool = False
    
    # Section 80E - Education Loan Interest
    education_loan_interest: Decimal = Field(default=0, ge=0)
    
    # Section 80G - Donations
    donations_eligible_100: Decimal = Field(default=0, ge=0)
    donations_eligible_50: Decimal = Field(default=0, ge=0)
    
    # Section 80GG - Rent Paid (without HRA)
    rent_paid: Decimal = Field(default=0, ge=0)
    
    # Section 80GGC - Political Donations
    political_donations: Decimal = Field(default=0, ge=0)
    
    # Section 80EE - First Home Loan Interest (additional)
    first_home_loan_interest: Decimal = Field(default=0, ge=0)
    
    # Section 80EEA - Affordable Home Loan Interest
    affordable_home_interest: Decimal = Field(default=0, ge=0)
    
    # Section 80EEB - EV Loan Interest
    ev_loan_interest: Decimal = Field(default=0, ge=0)
    
    # Section 80U - Disability
    disability_percentage: int = Field(default=0, ge=0, le=100)
    
    # Section 80DD - Dependent Disability
    dependent_disability_percentage: int = Field(default=0, ge=0, le=100)
    
    # Section 80DDB - Medical Treatment
    medical_treatment_cost: Decimal = Field(default=0, ge=0)
    
    # Section 80TTA - Savings Interest (non-senior)
    savings_account_interest: Decimal = Field(default=0, ge=0)
    
    # Section 80TTB - Savings Interest (senior citizen)
    total_interest_senior: Decimal = Field(default=0, ge=0)
    
    # House Property
    rental_income: Decimal = Field(default=0, ge=0)
    municipal_tax_paid: Decimal = Field(default=0, ge=0)
    home_loan_interest: Decimal = Field(default=0, ge=0)
    is_self_occupied: bool = True
    
    # Capital Gains
    equity_stcg: Decimal = Field(default=0, ge=0)
    equity_ltcg: Decimal = Field(default=0, ge=0)
    other_stcg: Decimal = Field(default=0, ge=0)
    other_ltcg: Decimal = Field(default=0, ge=0)
    indexation_benefit: Decimal = Field(default=0, ge=0)
    
    # Other Income Sources
    fd_interest: Decimal = Field(default=0, ge=0)
    dividend_income: Decimal = Field(default=0, ge=0)
    other_income: Decimal = Field(default=0, ge=0)
    
    # Additional context for rule engine
    gross_salary: Decimal = Field(default=0, ge=0)
    is_senior_citizen: bool = False
    is_super_senior_citizen: bool = False


class DeductionResponse(BaseModel):
    """Response after processing deductions through rule engine"""
    user_id: str
    financial_year: str
    total_deductions: float
    deduction_breakdown: Dict[str, float]
    taxable_income_old_regime: float
    taxable_income_new_regime: float
    warnings: Optional[List[str]] = None
    recommendations: Optional[List[str]] = None


@router.post("/submit", status_code=status.HTTP_201_CREATED, response_model=DeductionResponse)
async def submit_deductions(deductions: DeductionInput) -> Dict:
    """
    Submit all 43 deduction questions from rule engine
    Processes through executor.py to calculate eligible deductions
    
    Flow:
    1. Receive all deduction inputs from frontend form
    2. Convert to facts dictionary for rule engine
    3. Run through tax_engine/rules/engine.py
    4. Calculate deductions under old regime (new regime has minimal deductions)
    5. Return breakdown with taxable income for both regimes
    
    Returns:
    - Total eligible deductions (old regime)
    - Breakdown by section (80C, 80D, house property, etc.)
    - Taxable income for old vs new regime
    - Warnings (exceeded limits, missing documentation, etc.)
    - Recommendations (optimize deductions, switch regime, etc.)
    """
    try:
        # Import rule engine
        from backend.tax_engine.rules.engine import run_rules
        
        # Convert Pydantic model to facts dictionary
        facts = deductions.model_dump()
        
        # Run rules to calculate deductions
        result = run_rules(facts, regime="old", financial_year=deductions.financial_year, explain=False)
        
        # Extract deduction breakdown
        deduction_breakdown = {
            "section_80c": float(result.get("section_80c_deduction", 0)),
            "section_80ccd1b": float(result.get("section_80ccd1b_deduction", 0)),
            "section_80d": float(result.get("section_80d_deduction", 0)),
            "section_80e": float(result.get("section_80e_deduction", 0)),
            "section_80g": float(result.get("section_80g_deduction", 0)),
            "section_80gg": float(result.get("section_80gg_deduction", 0)),
            "section_80ggc": float(result.get("section_80ggc_deduction", 0)),
            "section_80ee": float(result.get("section_80ee_deduction", 0)),
            "section_80eea": float(result.get("section_80eea_deduction", 0)),
            "section_80eeb": float(result.get("section_80eeb_deduction", 0)),
            "section_80u": float(result.get("section_80u_deduction", 0)),
            "section_80dd": float(result.get("section_80dd_deduction", 0)),
            "section_80ddb": float(result.get("section_80ddb_deduction", 0)),
            "section_80tta": float(result.get("section_80tta_deduction", 0)),
            "section_80ttb": float(result.get("section_80ttb_deduction", 0)),
            "house_property_loss": float(result.get("house_property_income", 0)),  # Negative value = loss
        }
        
        # Calculate total deductions
        total_deductions = sum(v for v in deduction_breakdown.values() if v > 0)
        
        # House property loss is capped at -2L and reduces total income
        house_property_adjustment = min(0, deduction_breakdown["house_property_loss"])
        
        # Calculate taxable income (gross - deductions)
        gross_total_income = float(facts.get("gross_salary", 0))
        taxable_income_old = max(0, gross_total_income - total_deductions + house_property_adjustment)
        taxable_income_new = max(0, gross_total_income)  # New regime has no deductions
        
        # Generate warnings
        warnings = []
        if deduction_breakdown["section_80c"] >= 150000:
            warnings.append("Section 80C limit of ₹1.5L reached. Additional investments won't provide extra deduction.")
        if facts.get("health_insurance_self", 0) + facts.get("health_insurance_parents", 0) > 50000 and not facts.get("parents_senior_citizen"):
            warnings.append("80D deduction capped at ₹50K for non-senior citizens")
        if house_property_adjustment < -200000:
            warnings.append("House property loss exceeds ₹2L cap. Only ₹2L can be set off this year.")
        
        # Generate recommendations
        recommendations = []
        if deduction_breakdown["section_80c"] < 150000:
            shortfall = 150000 - deduction_breakdown["section_80c"]
            recommendations.append(f"Consider investing ₹{shortfall:,.0f} more in 80C to maximize deduction")
        if facts.get("nps_extra_80ccd1b", 0) == 0:
            recommendations.append("Consider NPS Tier-1 contribution for additional ₹50K deduction under 80CCD(1B)")
        
        # Return data matching DeductionResponse model
        return {
            "user_id": deductions.user_id,
            "financial_year": deductions.financial_year,
            "total_deductions": total_deductions,
            "deduction_breakdown": deduction_breakdown,
            "taxable_income_old_regime": taxable_income_old,
            "taxable_income_new_regime": taxable_income_new,
            "warnings": warnings if warnings else None,
            "recommendations": recommendations if recommendations else None
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing deductions: {str(e)}"
        )


@router.get("/{session_id}")
async def get_deductions(session_id: str) -> Dict:
    """
    Retrieve saved deductions for a session
    Compatible with both user_id and session_id
    (Will integrate with DB later)
    """
    # TODO: Fetch from database
    return {
        "status": "success",
        "message": "Deductions retrieved",
        "data": {
            "session_id": session_id,
            "note": "Database integration pending - will return saved deduction data"
        }
    }


@router.get("/metadata/all")
async def get_all_deductions_metadata() -> Dict:
    """
    Get metadata about all 43 deductions
    Returns section codes, names, limits, eligibility criteria
    Useful for frontend to display help text and validation rules
    """
    metadata = {
        "80C": {
            "name": "Section 80C - Investments & Savings",
            "limit": 150000,
            "components": [
                {"code": "epf", "name": "Employee Provident Fund", "limit": None},
                {"code": "ppf", "name": "Public Provident Fund", "limit": None},
                {"code": "lic", "name": "LIC Premium", "limit": None},
                {"code": "elss", "name": "Equity Linked Savings Scheme", "limit": None},
                {"code": "nsc", "name": "National Savings Certificate", "limit": None},
                {"code": "sukanya", "name": "Sukanya Samriddhi Yojana", "limit": None},
                {"code": "tuition", "name": "Tuition Fees (2 children)", "limit": None},
                {"code": "home_loan_principal", "name": "Home Loan Principal", "limit": None},
                {"code": "pension", "name": "Pension Scheme", "limit": None},
                {"code": "nps_80c", "name": "NPS Contribution", "limit": None}
            ],
            "note": "Combined limit of ₹1.5L across all components"
        },
        "80CCD1B": {
            "name": "Section 80CCD(1B) - NPS Extra",
            "limit": 50000,
            "note": "Additional deduction over 80C limit"
        },
        "80D": {
            "name": "Section 80D - Health Insurance",
            "limit": "₹25K (self) + ₹25K (parents) or ₹50K if senior citizen",
            "components": [
                {"code": "self", "name": "Self & Family Premium", "limit": 25000},
                {"code": "parents", "name": "Parents Premium", "limit": 25000},
                {"code": "checkup", "name": "Preventive Health Checkup", "limit": 5000}
            ]
        },
        "80E": {
            "name": "Section 80E - Education Loan Interest",
            "limit": "No limit",
            "note": "Only interest component, for 8 years"
        },
        "80G": {
            "name": "Section 80G - Donations",
            "limit": "50% or 100% of donation based on institution"
        },
        "80TTA": {
            "name": "Section 80TTA - Savings Interest (Non-Senior)",
            "limit": 10000
        },
        "80TTB": {
            "name": "Section 80TTB - Interest Income (Senior Citizen)",
            "limit": 50000
        }
    }
    
    return {
        "status": "success",
        "data": metadata
    }


@router.post("/validate")
async def validate_deductions(deduction_data: DeductionInput) -> Dict:
    """
    Validate deduction values without submitting
    Frontend helper for real-time validation
    """
    try:
        errors = []
        warnings = []
        
        # Validate 80C limit
        sec_80c_total = (
            float(deduction_data.epf_employee) +
            float(deduction_data.ppf) +
            float(deduction_data.lic_premium) +
            float(deduction_data.elss) +
            float(deduction_data.nsc) +
            float(deduction_data.sukanya_samriddhi) +
            float(deduction_data.tuition_fees) +
            float(deduction_data.home_loan_principal) +
            float(deduction_data.pension_scheme) +
            float(deduction_data.nps_80c)
        )
        
        if sec_80c_total > 150000:
            errors.append({
                "field": "section_80c",
                "message": f"Section 80C total (₹{sec_80c_total:,.0f}) exceeds maximum limit of ₹1,50,000"
            })
        
        # Validate 80CCD(1B) limit
        if float(deduction_data.nps_extra_80ccd1b) > 50000:
            errors.append({
                "field": "nps_extra_80ccd1b",
                "message": "NPS 80CCD(1B) cannot exceed ₹50,000"
            })
        
        # Validate 80D limits
        health_self_limit = 25000 if deduction_data.age < 60 else 50000
        if float(deduction_data.health_insurance_self) > health_self_limit:
            errors.append({
                "field": "health_insurance_self",
                "message": f"Health insurance (self) cannot exceed ₹{health_self_limit:,}"
            })
        
        health_parents_limit = 25000 if not deduction_data.parents_senior_citizen else 50000
        if float(deduction_data.health_insurance_parents) > health_parents_limit:
            errors.append({
                "field": "health_insurance_parents",
                "message": f"Health insurance (parents) cannot exceed ₹{health_parents_limit:,}"
            })
        
        return {
            "status": "success" if not errors else "validation_failed",
            "is_valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error validating deductions: {str(e)}"
        )
