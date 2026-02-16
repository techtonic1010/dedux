"""
FastAPI endpoints for tax calculation
Calculates tax under old vs new regime after applying all deductions
"""
from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, Field
from typing import Dict, List, Optional
from decimal import Decimal


router = APIRouter(prefix="/api/tax", tags=["Tax Calculation"])


class TaxCalculationInput(BaseModel):
    """Complete input for tax calculation (income + deductions)"""
    user_id: str
    financial_year: str = Field(default="2024-25")
    
    # Income (from /api/income/submit)
    gross_total_income: Decimal = Field(ge=0)
    salary_income: Decimal = Field(default=0, ge=0)
    house_property_income: Decimal = Field(default=0)  # Can be negative (loss)
    capital_gains_stcg: Decimal = Field(default=0, ge=0)
    capital_gains_ltcg: Decimal = Field(default=0, ge=0)
    other_income: Decimal = Field(default=0, ge=0)
    
    # Deductions (from /api/deductions/submit)
    total_deductions: Decimal = Field(default=0, ge=0)
    section_80c: Decimal = Field(default=0, ge=0)
    section_80d: Decimal = Field(default=0, ge=0)
    section_80ccd1b: Decimal = Field(default=0, ge=0)
    other_deductions: Decimal = Field(default=0, ge=0)
    
    # Personal info
    age: int = Field(ge=0, le=120)
    regime_preference: Optional[str] = None  # "old", "new", or None (calculate both)


class TaxSlab(BaseModel):
    """Tax slab with rate"""
    income_from: float
    income_to: Optional[float]
    rate: float
    tax_on_slab: float


class RegimeTaxBreakdown(BaseModel):
    """Tax calculation for one regime"""
    regime_name: str
    gross_total_income: float
    total_deductions: float
    taxable_income: float
    tax_before_rebate: float
    rebate_87a: float
    surcharge: float
    health_cess: float
    total_tax: float
    effective_tax_rate: float
    tax_slabs: List[TaxSlab]


class TaxCalculationResponse(BaseModel):
    """Complete tax calculation response"""
    user_id: str
    financial_year: str
    old_regime: RegimeTaxBreakdown
    new_regime: RegimeTaxBreakdown
    recommended_regime: str
    savings_by_choosing_recommended: float


@router.post("/calculate", response_model=TaxCalculationResponse)
async def calculate_tax(input_data: TaxCalculationInput) -> Dict:
    """
    Calculate tax under old vs new regime
    Final step after income disclosure and deduction calculation
    
    Flow:
    1. Receive gross income and deductions
    2. Calculate taxable income for both regimes
       - Old regime: GTI - deductions
       - New regime: GTI (no deductions except 80CCD2, standard deduction)
    3. Apply tax slabs (different for old vs new)
    4. Add surcharge and cess
    5. Compare both regimes
    6. Recommend optimal regime
    
    Returns:
    - Tax breakdown for old regime (with deductions)
    - Tax breakdown for new regime (no deductions, lower rates)
    - Side-by-side comparison
    - Recommendation (which regime saves more)
    - Estimated take-home after tax
    """
    try:
        import json
        
        # Load tax regime configurations
        with open("/home/parth-ratnaparkhi/Desktop/dedux/backend/tax_engine/config/old_regime_2025.json", "r") as f:
            old_regime_config = json.load(f)
        
        # Calculate for OLD REGIME
        old_deductions = float(input_data.total_deductions)
        old_taxable_income = max(0, float(input_data.gross_total_income) - old_deductions)
        old_tax = calculate_tax_for_regime(
            taxable_income=old_taxable_income,
            regime="old",
            age=input_data.age,
            config=old_regime_config,
            gross_income=float(input_data.gross_total_income),
            total_deductions=old_deductions
        )
        
        # Calculate for NEW REGIME
        # New regime: Standard deduction ₹50,000 (FY 2024-25) or ₹75,000 (FY 2025-26)
        new_standard_deduction = 50000.0  # FY 2024-25
        new_deductions = new_standard_deduction
        new_taxable_income = max(0, float(input_data.gross_total_income) - new_deductions)
        new_tax = calculate_tax_for_regime(
            taxable_income=new_taxable_income,
            regime="new",
            age=input_data.age,
            config=old_regime_config,
            gross_income=float(input_data.gross_total_income),
            total_deductions=new_deductions
        )
        
        # Determine recommended regime
        recommended_regime = "old_regime" if old_tax["total_tax"] < new_tax["total_tax"] else "new_regime"
        savings = abs(old_tax["total_tax"] - new_tax["total_tax"])
        
        # Return matches TaxCalculationResponse model
        return {
            "user_id": input_data.user_id,
            "financial_year": input_data.financial_year,
            "old_regime": old_tax,
            "new_regime": new_tax,
            "recommended_regime": recommended_regime,
            "savings_by_choosing_recommended": savings
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating tax: {str(e)}"
        )


@router.post("/calculate/old")
async def calculate_old_regime_tax(input_data: TaxCalculationInput) -> Dict:
    """
    Calculate tax under OLD regime (with deductions)
    Frontend compatibility endpoint
    """
    try:
        # Calculate taxable income (GTI - deductions)
        taxable_income = float(input_data.gross_total_income) - float(input_data.total_deductions)
        
        # Calculate tax using old regime rates
        tax_details = calculate_tax_for_regime(taxable_income, "old", input_data.age, {})
        
        return {
            "status": "success",
            "regime": "old",
            "gross_total_income": float(input_data.gross_total_income),
            "total_deductions": float(input_data.total_deductions),
            "taxable_income": taxable_income,
            "tax_payable": tax_details["total_tax"],
            "effective_rate": tax_details["effective_rate"]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error calculating old regime tax: {str(e)}"
        )


@router.post("/calculate/new")
async def calculate_new_regime_tax(input_data: TaxCalculationInput) -> Dict:
    """
    Calculate tax under NEW regime (no deductions, lower rates)
    Frontend compatibility endpoint
    """
    try:
        # Calculate taxable income (no deductions except standard deduction)
        taxable_income = float(input_data.gross_total_income)
        
        # Calculate tax using new regime rates
        tax_details = calculate_tax_for_regime(taxable_income, "new", input_data.age, {})
        
        return {
            "status": "success",
            "regime": "new",
            "gross_total_income": float(input_data.gross_total_income),
            "total_deductions": 0,  # New regime doesn't allow deductions
            "taxable_income": taxable_income,
            "tax_payable": tax_details["total_tax"],
            "effective_rate": tax_details["effective_rate"]
        }
        
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error calculating new regime tax: {str(e)}"
        )


@router.post("/compare")
async def compare_tax_regimes(input_data: TaxCalculationInput) -> Dict:
    """
    Compare old vs new regime
    Alias for /calculate endpoint for frontend compatibility
    """
    return await calculate_tax(input_data)


def calculate_tax_for_regime(
    taxable_income: float, 
    regime: str, 
    age: int, 
    config: Dict,
    gross_income: float = 0,
    total_deductions: float = 0
) -> Dict:
    """
    Calculate tax for a specific regime
    Helper function for tax slab calculation
    
    Args:
        taxable_income: Income after deductions
        regime: "old" or "new"
        age: Taxpayer age
        config: Tax regime configuration
        gross_income: Gross total income before deductions
        total_deductions: Total deductions applied
    """
    # Tax slabs (2025 - simplified for example)
    if regime == "old":
        if age < 60:
            slabs = [
                {"from": 0, "to": 250000, "rate": 0},
                {"from": 250000, "to": 500000, "rate": 5},
                {"from": 500000, "to": 1000000, "rate": 20},
                {"from": 1000000, "to": None, "rate": 30}
            ]
        else:
            slabs = [
                {"from": 0, "to": 300000, "rate": 0},
                {"from": 300000, "to": 500000, "rate": 5},
                {"from": 500000, "to": 1000000, "rate": 20},
                {"from": 1000000, "to": None, "rate": 30}
            ]
    else:  # new regime
        slabs = [
            {"from": 0, "to": 300000, "rate": 0},
            {"from": 300000, "to": 700000, "rate": 5},
            {"from": 700000, "to": 1000000, "rate": 10},
            {"from": 1000000, "to": 1200000, "rate": 15},
            {"from": 1200000, "to": 1500000, "rate": 20},
            {"from": 1500000, "to": None, "rate": 30}
        ]
    
    # Calculate tax slab-wise
    tax_before_rebate = 0
    tax_slabs_breakdown = []
    
    for slab in slabs:
        if taxable_income > slab["from"]:
            income_in_slab = min(
                taxable_income - slab["from"],
                (slab["to"] - slab["from"]) if slab["to"] else taxable_income
            )
            tax_on_slab = income_in_slab * slab["rate"] / 100
            tax_before_rebate += tax_on_slab
            
            tax_slabs_breakdown.append({
                "income_from": slab["from"],
                "income_to": slab["to"],
                "rate": slab["rate"],
                "tax_on_slab": tax_on_slab
            })
    
    # Rebate under Section 87A
    # Old regime: ₹12,500 if income <= ₹5L
    # New regime: ₹25,000 if income <= ₹7L
    rebate_limit = 500000 if regime == "old" else 700000
    rebate_amount = 12500 if regime == "old" else 25000
    rebate_87a = min(tax_before_rebate, rebate_amount) if taxable_income <= rebate_limit else 0
    
    # Surcharge (if income > 50L)
    surcharge = 0
    if taxable_income > 5000000:
        surcharge = (tax_before_rebate - rebate_87a) * 0.10  # 10% surcharge
    
    # Health and Education Cess (4%)
    health_cess = (tax_before_rebate - rebate_87a + surcharge) * 0.04
    
    # Total tax
    total_tax = tax_before_rebate - rebate_87a + surcharge + health_cess
    
    # Effective tax rate
    effective_rate = (total_tax / taxable_income * 100) if taxable_income > 0 else 0
    
    return {
        "regime_name": regime.upper().replace("_", " "),
        "gross_total_income": gross_income,  # Fixed: was wrongly set to taxable_income
        "total_deductions": total_deductions,  # Fixed: now receives actual deductions
        "taxable_income": taxable_income,
        "tax_before_rebate": tax_before_rebate,
        "rebate_87a": rebate_87a,
        "surcharge": surcharge,
        "health_cess": health_cess,
        "total_tax": total_tax,
        "effective_tax_rate": round(effective_rate, 2),
        "tax_slabs": tax_slabs_breakdown
    }


@router.get("/{user_id}")
async def get_tax_calculation(user_id: str) -> Dict:
    """
    Retrieve saved tax calculation for a user
    (Will integrate with DB later)
    """
    # TODO: Fetch from database
    return {
        "status": "success",
        "message": "Tax calculation retrieved",
        "data": {
            "user_id": user_id,
            "note": "Database integration pending - will return saved tax calculation"
        }
    }


@router.get("/regimes/compare")
async def compare_regimes() -> Dict:
    """
    Get metadata about old vs new regime
    Helps users understand differences
    """
    comparison = {
        "old_regime": {
            "name": "Old Tax Regime (FY 2024-25)",
            "key_features": [
                "Lower tax rates",
                "All deductions allowed (80C, 80D, house property, etc.)",
                "Standard deduction ₹50,000",
                "Rebate under 87A up to ₹5L income"
            ],
            "best_for": "People with high deductions (>₹2.5L annually)",
            "basic_exemption": "₹2.5L (₹3L for senior citizens)"
        },
        "new_regime": {
            "name": "New Tax Regime (FY 2024-25)",
            "key_features": [
                "Higher basic exemption (₹3L)",
                "Lower tax rates in middle slabs",
                "No deductions allowed (except 80CCD2)",
                "Rebate under 87A up to ₹7L income"
            ],
            "best_for": "People with low deductions (<₹1L annually)",
            "basic_exemption": "₹3L"
        },
        "decision_factors": [
            "Total annual deductions",
            "Gross income level",
            "Investment in 80C, 80D, house property",
            "Age (senior citizen benefits in old regime)"
        ]
    }
    
    return {
        "status": "success",
        "data": comparison
    }


@router.post("/{user_id}/download")
async def download_tax_computation(user_id: str) -> Dict:
    """
    Download tax computation as PDF
    Includes detailed breakdown, slab-wise calculation, deductions
    
    TODO: Generate PDF with:
    - Income sources breakdown
    - Deduction details
    - Tax calculation (both regimes)
    - Tax payment schedule
    """
    # TODO: Generate PDF
    return {
        "status": "pending",
        "message": "PDF download feature coming soon",
        "data": {
            "user_id": user_id,
            "format": "PDF",
            "note": "Will generate complete tax computation sheet"
        }
    }
