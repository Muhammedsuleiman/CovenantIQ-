from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.user import User
from app.models.loan import LoanAgreement
from app.models.borrower_financials import BorrowerFinancial
from app.schemas.financial import BorrowerFinancialResponse, FinancialCreate
from app.api.deps import get_current_user
from typing import List
from uuid import UUID
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/loans", tags=["Financials"])

@router.get("/{loan_id}/financials", response_model=List[BorrowerFinancialResponse])
def get_loan_financials(
    loan_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all financial records for a specific loan"""
    # Verify loan belongs to user
    loan = db.query(LoanAgreement).filter(
        LoanAgreement.id == UUID(loan_id),
        LoanAgreement.user_id == current_user.id
    ).first()
    
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found"
        )
    
    # Get financials ordered by reporting period (most recent first)
    financials = db.query(BorrowerFinancial).filter(
        BorrowerFinancial.loan_agreement_id == UUID(loan_id)
    ).order_by(BorrowerFinancial.reporting_period.desc()).all()
    
    return [BorrowerFinancialResponse.from_orm(f) for f in financials]

@router.post("/{loan_id}/financials", response_model=BorrowerFinancialResponse, status_code=status.HTTP_201_CREATED)
def create_loan_financial(
    loan_id: str,
    financial_data: FinancialCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Add a new financial record for a loan"""
    # Verify loan belongs to user
    loan = db.query(LoanAgreement).filter(
        LoanAgreement.id == UUID(loan_id),
        LoanAgreement.user_id == current_user.id
    ).first()
    
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found"
        )
    
    # Prepare custom_metrics - merge any provided custom_metrics with additional fields
    custom_metrics = financial_data.custom_metrics or {}

    # Store additional fields in custom_metrics if provided
    additional_fields = ['total_equity', 'cash_and_equivalents', 'capex']
    for field in additional_fields:
        if hasattr(financial_data, field):
            value = getattr(financial_data, field)
            if value is not None:
                custom_metrics[field] = float(value)

    # Create financial record
    financial = BorrowerFinancial(
        loan_agreement_id=UUID(loan_id),
        reporting_period=financial_data.reporting_period,
        revenue=financial_data.revenue,
        ebitda=financial_data.ebitda,
        total_debt=financial_data.total_debt,
        total_assets=financial_data.total_assets,
        interest_expense=financial_data.interest_expense,
        free_cash_flow=financial_data.free_cash_flow,
        custom_metrics=custom_metrics
    )
    
    db.add(financial)
    db.commit()
    db.refresh(financial)
    
    logger.info(f"Created financial record for loan {loan_id}, period {financial_data.reporting_period}")
    
    return BorrowerFinancialResponse.from_orm(financial)
