"""
Seed demo account with sample loan data including ESG covenants.
Run this to create a demo user for hackathon judges.
"""
import asyncio
from datetime import date, timedelta, datetime
from decimal import Decimal
from app.database import SessionLocal
from app.models.user import User
from app.models.loan import LoanAgreement
from app.models.covenant import Covenant, CovenantMeasurement
from app.models.alert import Alert
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def create_demo_data():
    db = SessionLocal()
    
    try:
        # Check if demo user exists
        demo_user = db.query(User).filter(User.email == "demo@covenantiq.com").first()
        if demo_user:
            print("Demo user already exists!")
            return
        
        # Create demo user
        demo_user = User(
            email="demo@covenantiq.com",
            hashed_password=pwd_context.hash("demo123"),
            full_name="Demo User",
            company="Demo Financial Corp",
            role="admin",
            is_active=True
        )
        db.add(demo_user)
        db.commit()
        db.refresh(demo_user)
        print(f"Created demo user: {demo_user.email}")
        
        # Sample loans with ESG focus
        loans_data = [
            {
                "title": "Green Energy Corp - €15M Sustainability-Linked Loan",
                "borrower_name": "Green Energy Corporation",
                "loan_amount": 15000000,
                "currency": "EUR",
                "origination_date": date(2024, 1, 15),
                "maturity_date": date(2029, 1, 15),
                "covenants": [
                    {
                        "type": "esg",
                        "name": "Carbon Emissions Reduction",
                        "description": "Reduce Scope 1 & 2 emissions by 25% by 2026",
                        "threshold": 75,  # 75% of baseline
                        "operator": "less_or_equal",
                        "category": "carbon_emissions",
                        "frequency": "annual",
                        "current_value": 82
                    },
                    {
                        "type": "esg",
                        "name": "Renewable Energy Capacity",
                        "description": "Maintain renewable energy capacity above 60%",
                        "threshold": 60,
                        "operator": "greater_or_equal",
                        "category": "renewable_energy",
                        "frequency": "quarterly",
                        "current_value": 68
                    },
                    {
                        "type": "financial",
                        "name": "Debt Service Coverage Ratio",
                        "description": "Maintain DSCR of at least 1.25x",
                        "threshold": 1.25,
                        "operator": "greater_or_equal",
                        "category": None,
                        "frequency": "quarterly",
                        "current_value": 1.45
                    }
                ]
            },
            {
                "title": "EcoTech Manufacturing - €8M Green Facility",
                "borrower_name": "EcoTech Manufacturing Ltd",
                "loan_amount": 8000000,
                "currency": "EUR",
                "origination_date": date(2023, 6, 1),
                "maturity_date": date(2028, 6, 1),
                "covenants": [
                    {
                        "type": "esg",
                        "name": "Water Usage Efficiency",
                        "description": "Reduce water consumption per unit by 15%",
                        "threshold": 85,  # 85% of baseline
                        "operator": "less_or_equal",
                        "category": "water_usage",
                        "frequency": "semi-annual",
                        "current_value": 78
                    },
                    {
                        "type": "esg",
                        "name": "Waste Recycling Rate",
                        "description": "Achieve 70% waste recycling rate",
                        "threshold": 70,
                        "operator": "greater_or_equal",
                        "category": "waste_reduction",
                        "frequency": "annual",
                        "current_value": 74
                    },
                    {
                        "type": "financial",
                        "name": "Total Leverage Ratio",
                        "description": "Total Debt to EBITDA not to exceed 3.5x",
                        "threshold": 3.5,
                        "operator": "less_or_equal",
                        "category": None,
                        "frequency": "quarterly",
                        "current_value": 2.8
                    }
                ]
            },
            {
                "title": "Diversity Leaders Inc - €5M Social Impact Loan",
                "borrower_name": "Diversity Leaders Inc",
                "loan_amount": 5000000,
                "currency": "EUR",
                "origination_date": date(2024, 3, 1),
                "maturity_date": date(2027, 3, 1),
                "covenants": [
                    {
                        "type": "esg",
                        "name": "Board Diversity Target",
                        "description": "Maintain at least 40% diverse board representation",
                        "threshold": 40,
                        "operator": "greater_or_equal",
                        "category": "dei_metrics",
                        "frequency": "annual",
                        "current_value": 45
                    },
                    {
                        "type": "financial",
                        "name": "Interest Coverage Ratio",
                        "description": "EBITDA to Interest Expense of at least 3.0x",
                        "threshold": 3.0,
                        "operator": "greater_or_equal",
                        "category": None,
                        "frequency": "quarterly",
                        "current_value": 3.2
                    }
                ]
            }
        ]
        
        print(f"Creating {len(loans_data)} demo loans...")
        
        for loan_data in loans_data:
            # Create loan
            loan = LoanAgreement(
                user_id=demo_user.id,
                title=loan_data["title"],
                borrower_name=loan_data["borrower_name"],
                loan_amount=loan_data["loan_amount"],
                currency=loan_data["currency"],
                origination_date=loan_data["origination_date"],
                maturity_date=loan_data["maturity_date"],
                status="active",
                ai_extraction_status="completed",
                ai_extraction_result={"demo": True}
            )
            db.add(loan)
            db.commit()
            db.refresh(loan)
            print(f"  Created loan: {loan.title}")
            
            # Create covenants
            for cov_data in loan_data["covenants"]:
                covenant = Covenant(
                    loan_agreement_id=loan.id,
                    covenant_type=cov_data["type"],
                    covenant_name=cov_data["name"],
                    description=cov_data["description"],
                    threshold_value=cov_data["threshold"],
                    threshold_operator=cov_data["operator"],
                    esg_category=cov_data["category"],
                    frequency=cov_data["frequency"],
                    is_active=True
                )
                db.add(covenant)
                db.commit()
                db.refresh(covenant)
                
                # Create measurement for current period
                measurement = CovenantMeasurement(
                    covenant_id=covenant.id,
                    measurement_date=date.today() - timedelta(days=15),
                    actual_value=cov_data["current_value"],
                    threshold_value=cov_data["threshold"],
                    status=determine_status(cov_data["current_value"], cov_data["threshold"], cov_data["operator"]),
                    distance_to_breach=calculate_distance(cov_data["current_value"], cov_data["threshold"], cov_data["operator"]),
                    notes="Demo measurement"
                )
                db.add(measurement)
                print(f"    Added covenant: {covenant.covenant_name} ({covenant.covenant_type})")
        
        db.commit()
        print("\nDemo data created successfully!")
        print("\nLogin credentials:")
        print("Email: demo@covenantiq.com")
        print("Password: demo123")
        
    except Exception as e:
        print(f"Error creating demo data: {e}")
        db.rollback()
    finally:
        db.close()

def determine_status(actual, threshold, operator):
    """Determine compliance status"""
    if operator == "greater_or_equal":
        if actual >= threshold:
            return "compliant"
        elif actual >= threshold * 0.9:
            return "warning"
        else:
            return "breach"
    else:  # less_or_equal
        if actual <= threshold:
            return "compliant"
        elif actual <= threshold * 1.1:
            return "warning"
        else:
            return "breach"

def calculate_distance(actual, threshold, operator):
    """Calculate distance to breach"""
    if operator == "greater_or_equal":
        return float(actual - threshold)
    else:
        return float(threshold - actual)

if __name__ == "__main__":
    create_demo_data()
