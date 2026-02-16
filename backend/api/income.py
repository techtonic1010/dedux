"""
FastAPI endpoints for income disclosure
SINGLE PAGE - captures all income sources in one submission
"""
from fastapi import APIRouter, HTTPException, status
from typing import Dict, Optional
from backend.models.income import TotalIncome
from backend.utils.validators import (
    validate_salary_components,
    validate_house_property,
    validate_capital_gains,
    validate_total_income
)

router = APIRouter(prefix="/api/income", tags=["Income Disclosure"])


@router.post("/submit", status_code=status.HTTP_201_CREATED)
async def submit_all_income(income_data: TotalIncome) -> Dict:
    """
    SINGLE ENDPOINT - Submit all income sources at once
    
    This is designed for a single-page form where users fill:
    - Salary income (basic, allowances, bonus, employer contributions)
    - House property income (rental or self-occupied)
    - Capital gains (STCG, LTCG from equity, property, other assets)
    - Other sources (interest, dividends, misc income)
    
    The frontend sends ONE request with all data, and backend processes everything.
    
    Returns:
    - Complete income breakdown by source
    - Gross Total Income (starting point for tax calculation)
    - Validation warnings (if any)
    - Ready to proceed to deductions & tax calculation
    """
    try:
        # Validate all income components.
        validation_warnings = []
        
        # Validate salary.
        salary_dict = income_data.salary.model_dump()
        # 👉 Converts the salary Pydantic model into a normal Python dictionary.
        salary_dict['gross_salary'] = float(income_data.salary.gross_salary)
        # 👉 Ensures gross_salary is a float for numeric validation/calculations.
        is_valid, errors = validate_salary_components(salary_dict)
        # 👉 Runs business validation and gets result + error messages.
        validation_warnings.extend(errors)
        # 👉 Adds salary validation errors to the overall warnings list.
        
        # Validate house property
        property_dict = income_data.house_property.model_dump()
        is_valid, errors = validate_house_property(property_dict)
        validation_warnings.extend(errors)
        
        # Validate capital gains
        capital_gains_dict = income_data.capital_gains.model_dump()
        is_valid, errors = validate_capital_gains(capital_gains_dict)
        validation_warnings.extend(errors)
        
        # Validate total income
        income_dict = {'gross_total_income': float(income_data.gross_total_income)}
        is_valid, errors = validate_total_income(income_dict)
        validation_warnings.extend(errors)
        
        # Get detailed breakdown
        breakdown = income_data.get_income_breakdown()
        
        return {
            "status": "success",
            "message": "All income sources submitted successfully",
            "data": {
                "user_id": income_data.user_id,
                "financial_year": income_data.financial_year,
                "income_breakdown": breakdown,
                "gross_total_income": float(income_data.gross_total_income),
                "validation_warnings": validation_warnings if validation_warnings else None
            },
            "next_steps": [
                "Review extracted/entered income values",
                "Proceed to deductions input",
                "Calculate tax under both regimes"
            ]
        }
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Validation error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error processing income data: {str(e)}"
        )


@router.post("/calculate-gti")
async def calculate_gti(income_data: TotalIncome) -> Dict:
    """
    Calculate Gross Total Income from all sources
    Frontend helper endpoint for real-time GTI calculation
    """
    try:
        gti = float(income_data.gross_total_income)
        breakdown = income_data.get_income_breakdown()
        
        return {
            "status": "success",
            "gross_total_income": gti,
            "breakdown": breakdown
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Error calculating GTI: {str(e)}"
        )


@router.get("/{session_id}")
async def get_income(session_id: str) -> Dict:
    """
    Get income data for a session
    Frontend compatibility endpoint - accepts session_id
    """
    try:
        # TODO: Retrieve from database using session_id
        # For now, return mock structure
        return {
            "status": "success",
            "data": {
                "session_id": session_id,
                "gross_total_income": 0,
                "salary": {},
                "house_property": {},
                "capital_gains": {},
                "other_sources": {}
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Income data not found for session {session_id}"
        )


@router.get("/summary/{user_id}")
async def get_income_summary(user_id: str) -> Dict:
    """
    Retrieve saved income summary for a user
    (Will integrate with DB later)
    """
    # TODO: Fetch from database
    return {
        "status": "success",
        "message": "Income summary retrieved",
        "data": {
            "user_id": user_id,
            "note": "Database integration pending - will return saved income data"
        }
    }
