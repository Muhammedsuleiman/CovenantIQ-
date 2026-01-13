from pydantic import BaseModel, UUID4
from typing import Optional
from datetime import date, datetime
from decimal import Decimal

class BorrowerFinancialResponse(BaseModel):
    id: UUID4
    loan_agreement_id: UUID4
    reporting_period: date
    revenue: Optional[float]
    ebitda: Optional[float]
    total_debt: Optional[float]
    total_assets: Optional[float]
    interest_expense: Optional[float]
    free_cash_flow: Optional[float]
    custom_metrics: Optional[dict]
    created_at: datetime
    
    class Config:
        from_attributes = True

class FinancialCreate(BaseModel):
    reporting_period: date
    revenue: Optional[Decimal] = None
    ebitda: Optional[Decimal] = None
    total_debt: Optional[Decimal] = None
    total_assets: Optional[Decimal] = None
    interest_expense: Optional[Decimal] = None
    free_cash_flow: Optional[Decimal] = None
    # Additional fields (stored in custom_metrics)
    total_equity: Optional[Decimal] = None
    cash_and_equivalents: Optional[Decimal] = None
    capex: Optional[Decimal] = None
    custom_metrics: Optional[dict] = None
