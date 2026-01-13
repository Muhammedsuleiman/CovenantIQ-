from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database import get_db
from app.models.user import User
from app.models.loan import LoanAgreement
from app.models.covenant import Covenant
from app.schemas.loan import LoanResponse, CovenantResponse
from app.api.deps import get_current_user
from app.services.document_service import document_service
from app.services.claude_service import claude_service
from app.config import settings
from typing import List, Optional
from datetime import date
import os
import uuid as uuid_lib
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/loans", tags=["Loans"])

async def process_loan_extraction(loan_id: str, file_path: str, db: Session):
    """Background task to extract covenants from document"""
    try:
        logger.info(f"=== Starting extraction for loan {loan_id} ===")
        # Get loan
        from uuid import UUID
        loan = db.query(LoanAgreement).filter(LoanAgreement.id == UUID(loan_id)).first()
        if not loan:
            logger.error(f"Loan {loan_id} not found in database")
            return

        logger.info(f"Loan found: {loan.title}")
        loan.ai_extraction_status = "processing"
        db.commit()
        logger.info(f"Extraction status set to 'processing'")

        # Extract text from document (supports PDF, Word, images, text)
        logger.info(f"Extracting text from file: {file_path}")
        extracted_text = document_service.extract_text(file_path)
        logger.info(f"Text extraction completed. Length: {len(extracted_text) if extracted_text else 0} characters")
        
        if not extracted_text:
            loan.ai_extraction_status = "failed"
            db.commit()
            logger.error(f"Failed to extract text from document for loan {loan_id}")
            return

        # Extract covenants using Claude API
        logger.info(f"Starting Claude API extraction for loan {loan_id}")
        logger.info(f"Text length being sent to Claude: {len(extracted_text)} characters")
        extraction_result = await claude_service.extract_covenants_from_agreement(
            extracted_text,
            loan.title
        )
        logger.info(f"Claude API extraction completed for loan {loan_id}")
        logger.info(f"Extraction result keys: {list(extraction_result.keys())}")
        
        # Store full extraction result
        loan.ai_extraction_result = extraction_result
        
        # Update loan basic info if extracted
        logger.info(f"Updating loan basic info: borrower={extraction_result.get('borrower_name')}, amount={extraction_result.get('loan_amount')}")
        if extraction_result.get('borrower_name'):
            loan.borrower_name = extraction_result['borrower_name']
        if extraction_result.get('loan_amount'):
            loan.loan_amount = extraction_result['loan_amount']
        if extraction_result.get('currency'):
            loan.currency = extraction_result['currency']
        if extraction_result.get('origination_date'):
            loan.origination_date = date.fromisoformat(extraction_result['origination_date'])
        if extraction_result.get('maturity_date'):
            loan.maturity_date = date.fromisoformat(extraction_result['maturity_date'])

        # Create covenant records and measurements
        covenants_data = extraction_result.get('covenants', [])
        logger.info(f"Creating {len(covenants_data)} covenant records for loan {loan_id}")
        
        from app.models.covenant import CovenantMeasurement
        from app.models.alert import Alert
        from app.utils.helpers import determine_measurement_status, calculate_distance_to_breach
        from datetime import datetime
        
        for cov_data in covenants_data:
            covenant = Covenant(
                loan_agreement_id=loan.id,
                covenant_type=cov_data.get('covenant_type', 'financial'),
                covenant_name=cov_data.get('covenant_name', 'Unknown Covenant'),
                description=cov_data.get('description'),
                threshold_value=cov_data.get('threshold_value'),
                threshold_operator=cov_data.get('threshold_operator'),
                frequency=cov_data.get('frequency'),
                esg_category=cov_data.get('esg_category'),
                is_active=True
            )
            db.add(covenant)
            db.flush()  # Flush to get covenant ID
            
            # Create initial measurement if current_value exists
            current_value = cov_data.get('current_value')
            threshold_value = cov_data.get('threshold_value')
            threshold_operator = cov_data.get('threshold_operator')
            
            if current_value is not None and threshold_value is not None and threshold_operator:
                # Calculate status
                status = determine_measurement_status(
                    float(current_value),
                    float(threshold_value),
                    threshold_operator
                )
                
                # Calculate distance to breach
                distance = calculate_distance_to_breach(
                    float(current_value),
                    float(threshold_value),
                    threshold_operator
                )
                
                # Create measurement
                measurement = CovenantMeasurement(
                    covenant_id=covenant.id,
                    measurement_date=datetime.now().date(),
                    actual_value=str(current_value),
                    threshold_value=str(threshold_value),
                    status=status,
                    distance_to_breach=distance,
                    notes="Initial value from document extraction"
                )
                db.add(measurement)
                logger.info(f"  Created measurement for {covenant.covenant_name}: value={current_value}, status={status}")
                
                # Create alert if breach or warning
                if status in ['breach', 'warning']:
                    severity = 'critical' if status == 'breach' else 'high'
                    alert = Alert(
                        covenant_id=covenant.id,
                        loan_agreement_id=loan.id,
                        alert_type='breach' if status == 'breach' else 'warning',
                        severity=severity,
                        title=f"{'Covenant Breach' if status == 'breach' else 'Covenant Warning'}: {covenant.covenant_name}",
                        message=f"Current value ({current_value}) {'breaches' if status == 'breach' else 'approaches'} threshold ({threshold_value})",
                        is_read=False,
                        is_resolved=False
                    )
                    db.add(alert)
                    logger.info(f"  Created {severity} alert for {covenant.covenant_name}")

        # Create financial records if extracted
        financials_data = extraction_result.get('financials', [])
        if financials_data:
            logger.info(f"Creating {len(financials_data)} financial records for loan {loan_id}")
            from app.models.borrower_financials import BorrowerFinancial

            for fin_data in financials_data:
                # Parse reporting period
                reporting_period_str = fin_data.get('reporting_period')
                if not reporting_period_str:
                    logger.warning(f"Skipping financial record without reporting_period")
                    continue

                try:
                    reporting_period = date.fromisoformat(reporting_period_str)
                except (ValueError, TypeError) as e:
                    logger.warning(f"Invalid reporting_period format: {reporting_period_str}, skipping")
                    continue

                # Build custom_metrics for additional fields
                custom_metrics = {}
                if fin_data.get('total_equity') is not None:
                    custom_metrics['total_equity'] = float(fin_data['total_equity'])
                if fin_data.get('cash_and_equivalents') is not None:
                    custom_metrics['cash_and_equivalents'] = float(fin_data['cash_and_equivalents'])
                if fin_data.get('capex') is not None:
                    custom_metrics['capex'] = float(fin_data['capex'])

                # Create financial record
                financial = BorrowerFinancial(
                    loan_agreement_id=loan.id,
                    reporting_period=reporting_period,
                    revenue=fin_data.get('revenue'),
                    ebitda=fin_data.get('ebitda'),
                    total_debt=fin_data.get('total_debt'),
                    total_assets=fin_data.get('total_assets'),
                    interest_expense=fin_data.get('interest_expense'),
                    free_cash_flow=fin_data.get('free_cash_flow'),
                    custom_metrics=custom_metrics if custom_metrics else None
                )
                db.add(financial)
                logger.info(f"  Created financial record for period {reporting_period}: revenue={fin_data.get('revenue')}, ebitda={fin_data.get('ebitda')}")
        else:
            logger.info(f"No financial data extracted from document")

        loan.ai_extraction_status = "completed"
        db.commit()

        logger.info(f"=== Extraction completed successfully for loan {loan_id} ===")
        logger.info(f"Total covenants extracted: {len(covenants_data)}")
        logger.info(f"Loan status: {loan.status}, Extraction status: {loan.ai_extraction_status}")

    except Exception as e:
        logger.error(f"=== Error in background extraction for loan {loan_id} ===")
        logger.error(f"Error type: {type(e).__name__}")
        logger.error(f"Error message: {str(e)}")
        logger.exception(e)  # This will log the full stack trace
        if loan:
            loan.ai_extraction_status = "failed"
            db.commit()
            logger.info(f"Set extraction status to 'failed' for loan {loan_id}")

@router.post("/upload", response_model=LoanResponse, status_code=status.HTTP_201_CREATED)
async def upload_loan_agreement(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Upload loan agreement document (PDF, Word, images, text) and trigger AI extraction"""
    # Validate file type
    file_extension = os.path.splitext(file.filename)[1].lower()
    if file_extension not in settings.ALLOWED_FILE_EXTENSIONS:
        allowed = ', '.join(settings.ALLOWED_FILE_EXTENSIONS)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"File type not supported. Allowed types: {allowed}"
        )

    # Create upload directory
    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    # Save file with original extension
    file_id = str(uuid_lib.uuid4())
    file_path = os.path.join(settings.UPLOAD_DIR, f"{file_id}{file_extension}")
    
    with open(file_path, "wb") as f:
        content = await file.read()
        
        # Check file size
        if len(content) > settings.MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"File size exceeds {settings.MAX_UPLOAD_SIZE / 1024 / 1024}MB limit"
            )
        
        f.write(content)

    logger.info(f"Saved document to {file_path}")
    
    # Create loan record
    loan = LoanAgreement(
        user_id=current_user.id,
        title=title,
        document_path=file_path,
        ai_extraction_status="pending",
        status="active",
        currency="EUR"
    )
    
    db.add(loan)
    db.commit()
    db.refresh(loan)
    
    # Trigger background extraction
    background_tasks.add_task(process_loan_extraction, str(loan.id), file_path, db)
    
    return LoanResponse.from_orm(loan)

@router.get("/", response_model=List[LoanResponse])
def list_loans(
    skip: int = 0,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all loans for the current user with pagination"""
    loans = db.query(
        LoanAgreement,
        func.count(Covenant.id).label('covenant_count')
    ).outerjoin(
        Covenant
    ).filter(
        LoanAgreement.user_id == current_user.id
    ).group_by(
        LoanAgreement.id
    ).all()
    
    result = []
    for loan, covenant_count in loans:
        loan_dict = LoanResponse.from_orm(loan).dict()
        loan_dict['covenant_count'] = covenant_count or 0
        result.append(LoanResponse(**loan_dict))
    
    return result

@router.get("/{loan_id}", response_model=LoanResponse)
def get_loan(
    loan_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get specific loan details"""
    from uuid import UUID
    
    loan = db.query(LoanAgreement).filter(
        LoanAgreement.id == UUID(loan_id),
        LoanAgreement.user_id == current_user.id
    ).first()
    
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found"
        )
    
    return LoanResponse.from_orm(loan)

@router.get("/{loan_id}/covenants", response_model=List[CovenantResponse])
def get_loan_covenants(
    loan_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get all covenants for a loan with latest measurement status"""
    from uuid import UUID
    from app.models.covenant import CovenantMeasurement
    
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
    
    covenants = db.query(Covenant).filter(
        Covenant.loan_agreement_id == UUID(loan_id),
        Covenant.is_active == True
    ).all()
    
    # Enrich with latest measurement
    result = []
    for covenant in covenants:
        latest = db.query(CovenantMeasurement).filter(
            CovenantMeasurement.covenant_id == covenant.id
        ).order_by(CovenantMeasurement.measurement_date.desc()).first()
        
        cov_dict = CovenantResponse.from_orm(covenant).dict()
        if latest:
            cov_dict['latest_status'] = latest.status
            cov_dict['latest_value'] = float(latest.actual_value)
        else:
            # New covenants without measurements default to 'compliant'
            cov_dict['latest_status'] = 'compliant'
            cov_dict['latest_value'] = None

        result.append(CovenantResponse(**cov_dict))
    
    return result

@router.delete("/{loan_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_loan(
    loan_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a loan and all associated data"""
    from uuid import UUID
    
    loan = db.query(LoanAgreement).filter(
        LoanAgreement.id == UUID(loan_id),
        LoanAgreement.user_id == current_user.id
    ).first()
    
    if not loan:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Loan not found"
        )
    
    # Delete file if exists
    if loan.document_path and os.path.exists(loan.document_path):
        try:
            os.remove(loan.document_path)
        except Exception as e:
            logger.error(f"Error deleting file: {e}")
    
    db.delete(loan)
    db.commit()
    
    logger.info(f"Deleted loan {loan_id}")
    return None
