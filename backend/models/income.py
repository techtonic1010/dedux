"""
Income input models for DEDUX
All income sources that need to be disclosed for tax calculation
"""
from pydantic import BaseModel, Field, field_validator
from typing import Optional
from decimal import Decimal


class SalaryIncome(BaseModel):
    """
    PRIMARY income source - Salary from employment
    Forms the core of salaried individual's income
    """
    basic_salary: Decimal = Field(default=0, ge=0, description="Basic salary component")
    hra_received: Decimal = Field(default=0, ge=0, description="House Rent Allowance received")
    special_allowance: Decimal = Field(default=0, ge=0, description="Special allowances")
    transport_allowance: Decimal = Field(default=0, ge=0, description="Transport/Conveyance allowance")
    other_allowances: Decimal = Field(default=0, ge=0, description="Other allowances")
    
    bonus: Decimal = Field(default=0, ge=0, description="Bonus received")
    incentives: Decimal = Field(default=0, ge=0, description="Performance incentives")
    arrears: Decimal = Field(default=0, ge=0, description="Arrears from previous years")
    
    # Employer contributions (shown as income, may get deductions later)
    employer_epf: Decimal = Field(default=0, ge=0, description="Employer's EPF contribution")
    employer_nps: Decimal = Field(default=0, ge=0, description="Employer's NPS contribution")
    
    perquisites: Decimal = Field(default=0, ge=0, description="Value of perquisites (taxable benefits)")
    
    # Professional tax already deducted (for records)
    professional_tax_paid: Decimal = Field(default=0, ge=0, description="Professional tax deducted")
    
    @property
    def gross_salary(self) -> Decimal:
        """Calculate total gross salary"""
        return (
            self.basic_salary +
            self.hra_received +
            self.special_allowance +
            self.transport_allowance +
            self.other_allowances +
            self.bonus +
            self.incentives +
            self.arrears +
            self.employer_epf +
            self.employer_nps +
            self.perquisites
        )


class HousePropertyIncome(BaseModel):
    """
    Income from House Property
    Common even among salaried individuals who own rental property
    """
    annual_rent_received: Decimal = Field(default=0, ge=0, description="Total rent received in the year")
    property_tax_paid: Decimal = Field(default=0, ge=0, description="Municipal/property tax paid")
    home_loan_interest: Decimal = Field(default=0, ge=0, description="Home loan interest paid (for let-out property)")
    
    is_self_occupied: bool = Field(default=True, description="Is the property self-occupied?")
    
    @property
    def net_annual_value(self) -> Decimal:
        """Calculate Net Annual Value (NAV)"""
        if self.is_self_occupied:
            return Decimal(0)  # Self-occupied property has zero NAV
        
        # For let-out: Rent - Property tax
        return max(Decimal(0), self.annual_rent_received - self.property_tax_paid)
    
    @property
    def income_from_house_property(self) -> Decimal:
        """
        Calculate income from house property
        NAV - 30% standard deduction - home loan interest
        Can be negative (loss)
        """
        nav = self.net_annual_value
        standard_deduction = nav * Decimal("0.30")
        return nav - standard_deduction - self.home_loan_interest


class CapitalGains(BaseModel):
    """
    Capital Gains from investments
    VERY COMMON now - most salaried people invest in equity/MF
    """
    # Short-term capital gains (holding < threshold)
    stcg_equity: Decimal = Field(default=0, ge=0, description="STCG from equity/equity MF (held < 1 year)")
    stcg_other: Decimal = Field(default=0, ge=0, description="STCG from other assets (property, debt MF, gold)")
    
    # Long-term capital gains (holding >= threshold)
    ltcg_equity: Decimal = Field(default=0, ge=0, description="LTCG from equity/equity MF (held >= 1 year)")
    ltcg_property: Decimal = Field(default=0, ge=0, description="LTCG from property sale")
    ltcg_other: Decimal = Field(default=0, ge=0, description="LTCG from other assets (debt MF, gold, bonds)")
    
    @property
    def total_stcg(self) -> Decimal:
        """Total short-term capital gains"""
        return self.stcg_equity + self.stcg_other
    
    @property
    def total_ltcg(self) -> Decimal:
        """Total long-term capital gains"""
        return self.ltcg_equity + self.ltcg_property + self.ltcg_other
    
    @property
    def total_capital_gains(self) -> Decimal:
        """Total capital gains (STCG + LTCG)"""
        return self.total_stcg + self.total_ltcg


class OtherSourcesIncome(BaseModel):
    """
    Income from Other Sources
    ALWAYS present - even small interest from savings account must be disclosed
    """
    savings_interest: Decimal = Field(default=0, ge=0, description="Interest from savings account")
    fd_interest: Decimal = Field(default=0, ge=0, description="Interest from Fixed Deposits")
    rd_interest: Decimal = Field(default=0, ge=0, description="Interest from Recurring Deposits")
    
    dividends: Decimal = Field(default=0, ge=0, description="Dividend income from stocks/MF")
    
    other_income: Decimal = Field(default=0, ge=0, description="Any other miscellaneous income")
    
    @property
    def total_interest_income(self) -> Decimal:
        """Total interest earned"""
        return self.savings_interest + self.fd_interest + self.rd_interest
    
    @property
    def total_other_sources(self) -> Decimal:
        """Total income from other sources"""
        return self.total_interest_income + self.dividends + self.other_income

    
class TotalIncome(BaseModel):
    """
    Complete income disclosure - aggregates all sources
    This is the PRIMARY input that will be used throughout the application
    """
    # User identification (optional for MVP, required later)
    user_id: Optional[str] = Field(default=None, description="User identifier")
    financial_year: str = Field(default="2024-25", description="Financial year for which income is declared")
    
    # All income heads
    salary: SalaryIncome = Field(default_factory=SalaryIncome)
    house_property: HousePropertyIncome = Field(default_factory=HousePropertyIncome)
    capital_gains: CapitalGains = Field(default_factory=CapitalGains)
    other_sources: OtherSourcesIncome = Field(default_factory=OtherSourcesIncome)
    
    @property
    def gross_total_income(self) -> Decimal:
        """
        Calculate Gross Total Income (before deductions)
        This is the starting point for tax calculation
        """
        return (
            self.salary.gross_salary +
            self.house_property.income_from_house_property +
            self.capital_gains.total_capital_gains +
            self.other_sources.total_other_sources
        )
    
    def get_income_breakdown(self) -> dict:
        """
        Returns a detailed breakdown of income by source
        Useful for display and debugging
        """
        return {
            "salary_income": float(self.salary.gross_salary),
            "house_property_income": float(self.house_property.income_from_house_property),
            "capital_gains": {
                "stcg": float(self.capital_gains.total_stcg),
                "ltcg": float(self.capital_gains.total_ltcg),
                "total": float(self.capital_gains.total_capital_gains)
            },
            "other_sources": float(self.other_sources.total_other_sources),
            "gross_total_income": float(self.gross_total_income)
        }
    
    @field_validator('financial_year')
    @classmethod
    def validate_financial_year(cls, v: str) -> str:
        """Validate financial year format"""
        if not v or len(v) < 7:
            raise ValueError("Financial year must be in format YYYY-YY (e.g., 2024-25)")
        return v
