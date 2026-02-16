"""
FastAPI endpoints for NEW REGIME tax deductions
Only 5 deductions allowed in New Tax Regime (FY 2025):
1. Standard Deduction (₹75,000)
2. Employer NPS 80CCD(2)
3. Home Loan Interest (let-out property only)
4. Agniveer Corpus 80CCH
5. Business deduction 80JJAA

CRITICAL: Strict Pydantic model - NO EXTRA FIELDS
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field, ConfigDict
from typing import Dict, Optional
from decimal import Decimal
from backend.tax_engine.rules.engine import run_rules, flatten_input
from backend.tax_engine.rules.loader import load_constants
import json


router = APIRouter(prefix="/api/deductions/new", tags=["New Regime Deductions"])


class NewRegimeDeductionInput(BaseModel):
    """
    Strict input model for New Regime deductions - ONLY 5 deductions allowed
    NO EXTRA FIELDS - Pydantic will reject any additional fields
    """
    model_config = ConfigDict(extra='forbid')  # ✅ Strict - no extra fields
    
    # Mandatory fields
    user_id: str = Field(..., description="User session ID")
    financial_year: str = Field(default="2024-25", description="Financial year")
    age: int = Field(..., ge=0, le=120, description="Age for tax calculation")
    
    # Income fields (needed for GTI calculation - same as old regime)
    gross_salary: Decimal = Field(default=Decimal(0), ge=0, description="Gross salary")
    income_from_house_property: Decimal = Field(default=Decimal(0), description="House property income (can be negative)")
    total_capital_gains: Decimal = Field(default=Decimal(0), ge=0, description="Total capital gains")
    income_from_other_sources: Decimal = Field(default=Decimal(0), ge=0, description="Other sources income")
    
    # NEW REGIME DEDUCTIONS (Only 5 allowed)
    
    # 1. Employer NPS 80CCD(2) - 10% of salary (private) or 14% (govt)
    employer_nps: Decimal = Field(default=Decimal(0), ge=0, description="Employer NPS contribution")
    is_government_employee: bool = Field(default=False, description="Is government employee?")
    
    # 2. Home Loan Interest (ONLY for let-out property, NOT self-occupied)
    home_loan_interest: Decimal = Field(default=Decimal(0), ge=0, description="Home loan interest")
    is_self_occupied: bool = Field(default=True, description="Is property self-occupied?")
    
    # 3. Agniveer Corpus Contribution 80CCH
    agniveer_contribution: Decimal = Field(default=Decimal(0), ge=0, description="Agniveer corpus contribution")
    
    # 4. Business deduction 80JJAA (30% of additional employee cost)
    additional_employee_cost: Decimal = Field(default=Decimal(0), ge=0, description="Additional employee cost")


class NewRegimeDeductionResponse(BaseModel):
    """Response model with computed deductions"""
    model_config = ConfigDict(extra='forbid')
    
    user_id: str
    financial_year: str
    gross_total_income: Decimal
    standard_deduction: Decimal  # ₹75,000
    employer_nps_deduction: Decimal  # 80CCD(2)
    home_loan_interest_deduction: Decimal  # Only for let-out
    agniveer_deduction: Decimal  # 80CCH
    business_deduction: Decimal  # 80JJAA
    total_deductions: Decimal
    taxable_income: Decimal


@router.post("/submit", response_model=NewRegimeDeductionResponse, status_code=status.HTTP_201_CREATED)
async def submit_new_regime_deductions(deduction_data: NewRegimeDeductionInput) -> NewRegimeDeductionResponse:
    """
    Submit New Regime deductions and calculate taxable income
    
    NEW REGIME RULES:
    - Standard Deduction: ₹75,000 (auto-applied)
    - Employer NPS 80CCD(2): 10% of salary (14% for govt employees)
    - Home Loan Interest: Only for let-out property (no cap)
    - Agniveer Corpus 80CCH: Full amount
    - Business 80JJAA: 30% of additional employee cost
    
    Returns computed deductions and taxable income
    """
    try:
        # Convert Pydantic model to dict
        input_dict = deduction_data.model_dump()
        
        # Load constants
        constants = load_constants("2025")
        
        # Flatten input (convert nested structure to flat dict)
        flattened_facts = flatten_input(input_dict)
        
        # Merge facts with constants
        facts_with_constants = {**flattened_facts, **constants}
        
        # Run NEW REGIME rules
        result = run_rules(
            facts=facts_with_constants,
            regime="new",  # 🔥 NEW REGIME
            financial_year=deduction_data.financial_year,
            explain=False
        )
        
        # Extract computed values (with defaults)
        gross_total_income = Decimal(str(result.get("gross_total_income", 0)))
        standard_deduction = Decimal(str(result.get("standard_deduction_amount", 75000)))
        employer_nps_deduction = Decimal(str(result.get("deduction_80ccd2", 0)))
        home_loan_deduction = Decimal(str(result.get("deduction_24b", 0)))
        agniveer_deduction = Decimal(str(result.get("deduction_80cch", 0)))
        business_deduction = Decimal(str(result.get("deduction_80jjaa", 0)))
        total_deductions = Decimal(str(result.get("total_deductions", 0)))
        taxable_income = Decimal(str(result.get("taxable_income", 0)))
        
        return NewRegimeDeductionResponse(
            user_id=deduction_data.user_id,
            financial_year=deduction_data.financial_year,
            gross_total_income=gross_total_income,
            standard_deduction=standard_deduction,
            employer_nps_deduction=employer_nps_deduction,
            home_loan_interest_deduction=home_loan_deduction,
            agniveer_deduction=agniveer_deduction,
            business_deduction=business_deduction,
            total_deductions=total_deductions,
            taxable_income=taxable_income
        )
        
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Validation error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error processing new regime deductions: {str(e)}"
        )


@router.get("/{user_id}", response_model=Dict)
async def get_new_regime_deductions(user_id: str) -> Dict:
    """
    Get previously submitted new regime deductions
    (For now returns placeholder - can add DB later)
    """
    # TODO: Fetch from database
    return {
        "status": "success",
        "message": "New regime deductions retrieved",
        "data": {
            "user_id": user_id,
            "deductions": {}
        }
    }


@router.post("/calculate-taxable-income", response_model=Dict)
async def calculate_new_regime_taxable_income(deduction_data: NewRegimeDeductionInput) -> Dict:
    """
    Calculate taxable income for New Regime (without saving)
    Frontend can use this for real-time calculation display
    """
    try:
        # Convert to dict
        input_dict = deduction_data.model_dump()
        
        # Load constants
        constants = load_constants("2025")
        
        # Flatten and merge
        flattened_facts = flatten_input(input_dict)
        facts_with_constants = {**flattened_facts, **constants}
        
        # Run rules
        result = run_rules(
            facts=facts_with_constants,
            regime="new",
            financial_year=deduction_data.financial_year,
            explain=True  # Include explanation
        )
        
        return {
            "status": "success",
            "data": {
                "gross_total_income": float(result.get("gross_total_income", 0)),
                "total_deductions": float(result.get("total_deductions", 0)),
                "taxable_income": float(result.get("taxable_income", 0)),
                "deduction_breakdown": {
                    "standard_deduction": float(result.get("standard_deduction_amount", 75000)),
                    "employer_nps_80ccd2": float(result.get("deduction_80ccd2", 0)),
                    "home_loan_interest_24b": float(result.get("deduction_24b", 0)),
                    "agniveer_80cch": float(result.get("deduction_80cch", 0)),
                    "business_80jjaa": float(result.get("deduction_80jjaa", 0))
                },
                "explanation": result.get("_explanation", [])
            }
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating taxable income: {str(e)}"
        )
