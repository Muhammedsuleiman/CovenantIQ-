"""
FIXED Seed script with CURRENT dates for proper predictions
Run this to replace old seed data
"""
import os
import sys
from datetime import date, timedelta
from decimal import Decimal

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.models.loan_agreement import LoanAgreement
from app.models.covenant import Covenant
from app.models.covenant_measurement import CovenantMeasurement
from app.models.borrower_financials import BorrowerFinancial
from app.models.alert import Alert

def seed_demo_data_fixed(user_email: str):
    """Create demo data with CURRENT dates for working predictions"""
    db = SessionLocal()

    from app.models.user import User
    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        print(f"❌ User not found: {user_email}")
        return

    print(f"✅ Creating demo data for user: {user.email}")

    # Calculate current dates for measurements
    today = date.today()
    # Use quarterly measurements: 3 months ago, 2 months ago, 1 month ago, 2 weeks ago
    q4 = today - timedelta(days=90)  # ~3 months ago
    q3 = today - timedelta(days=60)  # ~2 months ago
    q2 = today - timedelta(days=30)  # ~1 month ago
    q1 = today - timedelta(days=14)  # ~2 weeks ago

    try:
        # Clean existing data for this user
        print("\n🧹 Cleaning existing data...")
        db.query(CovenantMeasurement).filter(
            CovenantMeasurement.covenant_id.in_(
                db.query(Covenant.id).filter(
                    Covenant.loan_agreement_id.in_(
                        db.query(LoanAgreement.id).filter(LoanAgreement.user_id == user.id)
                    )
                )
            )
        ).delete(synchronize_session=False)

        db.query(Alert).filter(
            Alert.loan_agreement_id.in_(
                db.query(LoanAgreement.id).filter(LoanAgreement.user_id == user.id)
            )
        ).delete(synchronize_session=False)

        db.query(BorrowerFinancial).filter(
            BorrowerFinancial.loan_agreement_id.in_(
                db.query(LoanAgreement.id).filter(LoanAgreement.user_id == user.id)
            )
        ).delete(synchronize_session=False)

        db.query(Covenant).filter(
            Covenant.loan_agreement_id.in_(
                db.query(LoanAgreement.id).filter(LoanAgreement.user_id == user.id)
            )
        ).delete(synchronize_session=False)

        db.query(LoanAgreement).filter(LoanAgreement.user_id == user.id).delete()
        db.commit()

        # LOAN 1: TechCorp - COMPLIANT
        print("\n📊 Creating Loan 1: TechCorp Manufacturing Ltd (COMPLIANT)")
        loan1 = LoanAgreement(
            user_id=user.id,
            title="TechCorp Manufacturing Senior Facility",
            borrower_name="TechCorp Manufacturing Ltd",
            lender="Global Finance Partners",
            loan_amount=Decimal("25000000"),
            currency="EUR",
            origination_date=date(2023, 6, 1),
            maturity_date=date(2028, 6, 1),
            interest_rate=Decimal("4.25"),
            status="compliant",
            ai_extraction_status="completed"
        )
        db.add(loan1)
        db.flush()

        # TechCorp Covenant 1: DSCR (improving)
        cov1_1 = Covenant(
            loan_agreement_id=loan1.id,
            covenant_type="financial",
            covenant_name="Debt Service Coverage Ratio",
            description="Maintain DSCR of at least 2.0x",
            threshold_value=Decimal("2.0"),
            threshold_operator="greater_or_equal",
            frequency="quarterly"
        )
        db.add(cov1_1)
        db.flush()

        for dt, val in [(q4, 2.4), (q3, 2.5), (q2, 2.6), (q1, 2.7)]:
            db.add(CovenantMeasurement(
                covenant_id=cov1_1.id,
                measurement_date=dt,
                actual_value=Decimal(str(val)),
                status="compliant"
            ))

        # TechCorp Covenant 2: Leverage (improving)
        cov1_2 = Covenant(
            loan_agreement_id=loan1.id,
            covenant_type="financial",
            covenant_name="Total Leverage Ratio",
            description="Total Debt / EBITDA not to exceed 3.0x",
            threshold_value=Decimal("3.0"),
            threshold_operator="less_or_equal",
            frequency="quarterly"
        )
        db.add(cov1_2)
        db.flush()

        for dt, val in [(q4, 2.9), (q3, 2.7), (q2, 2.6), (q1, 2.3)]:
            db.add(CovenantMeasurement(
                covenant_id=cov1_2.id,
                measurement_date=dt,
                actual_value=Decimal(str(val)),
                status="compliant"
            ))

        print("   ✅ TechCorp: 2 covenants, all compliant")

        # LOAN 2: GreenTech - WARNING (declining DSCR)
        print("\n⚠️  Creating Loan 2: GreenTech Solutions Ltd (WARNING)")
        loan2 = LoanAgreement(
            user_id=user.id,
            title="GreenTech Solutions Sustainability-Linked Loan",
            borrower_name="GreenTech Solutions Ltd",
            lender="Sustainable Finance Corp",
            loan_amount=Decimal("15000000"),
            currency="GBP",
            origination_date=date(2023, 9, 1),
            maturity_date=date(2028, 9, 1),
            interest_rate=Decimal("3.85"),
            status="warning",
            ai_extraction_status="completed"
        )
        db.add(loan2)
        db.flush()

        # GreenTech Covenant 1: DSCR (DECLINING - YOUR HERO COVENANT!)
        cov2_1 = Covenant(
            loan_agreement_id=loan2.id,
            covenant_type="financial",
            covenant_name="Debt Service Coverage Ratio",
            description="Maintain DSCR of at least 1.5x",
            threshold_value=Decimal("1.5"),
            threshold_operator="greater_or_equal",
            frequency="quarterly"
        )
        db.add(cov2_1)
        db.flush()

        # Declining trend that will predict breach in ~45 days
        for dt, val, status in [
            (q4, 1.9, "compliant"),
            (q3, 1.7, "compliant"),
            (q2, 1.6, "warning"),
            (q1, 1.52, "warning")
        ]:
            db.add(CovenantMeasurement(
                covenant_id=cov2_1.id,
                measurement_date=dt,
                actual_value=Decimal(str(val)),
                status=status
            ))

        # Create predictive alert
        alert2_1 = Alert(
            covenant_id=cov2_1.id,
            loan_agreement_id=loan2.id,
            alert_type="predictive",
            severity="warning",
            title="Predicted Covenant Breach - DSCR Declining",
            message="Based on declining trend, DSCR predicted to breach threshold within 45 days",
            is_read=False
        )
        db.add(alert2_1)

        # GreenTech Covenant 2: Renewable Energy (ESG - fluctuating)
        cov2_2 = Covenant(
            loan_agreement_id=loan2.id,
            covenant_type="esg_environmental",
            covenant_name="Renewable Energy Target",
            description="Maintain at least 50% renewable energy usage",
            threshold_value=Decimal("50"),
            threshold_operator="greater_or_equal",
            frequency="quarterly",
            esg_category="environmental"
        )
        db.add(cov2_2)
        db.flush()

        for dt, val, status in [
            (q4, 55, "compliant"),
            (q3, 53, "compliant"),
            (q2, 51, "warning"),
            (q1, 52, "warning")
        ]:
            db.add(CovenantMeasurement(
                covenant_id=cov2_2.id,
                measurement_date=dt,
                actual_value=Decimal(str(val)),
                status=status
            ))

        # GreenTech Covenant 3: Carbon Emissions (ESG - one measurement)
        cov2_3 = Covenant(
            loan_agreement_id=loan2.id,
            covenant_type="esg_environmental",
            covenant_name="Carbon Emissions Reduction",
            description="Reduce emissions to ≤3,500 tonnes CO2e by 2026",
            threshold_value=Decimal("3500"),
            threshold_operator="less_or_equal",
            frequency="annual",
            esg_category="environmental"
        )
        db.add(cov2_3)
        db.flush()

        db.add(CovenantMeasurement(
            covenant_id=cov2_3.id,
            measurement_date=q1,
            actual_value=Decimal("4200"),
            status="warning"
        ))

        print("   ⚠️  GreenTech: 3 covenants (2 ESG), 1 predictive alert")

        # LOAN 3: RetailCo - BREACH
        print("\n🚨 Creating Loan 3: RetailCo Enterprises Inc (BREACH)")
        loan3 = LoanAgreement(
            user_id=user.id,
            title="RetailCo Enterprises Working Capital Facility",
            borrower_name="RetailCo Enterprises Inc",
            lender="Commercial Bank PLC",
            loan_amount=Decimal("8000000"),
            currency="USD",
            origination_date=date(2023, 1, 15),
            maturity_date=date(2026, 1, 15),
            interest_rate=Decimal("6.75"),
            status="breach",
            ai_extraction_status="completed"
        )
        db.add(loan3)
        db.flush()

        # RetailCo Covenant 1: Current Ratio (BREACH)
        cov3_1 = Covenant(
            loan_agreement_id=loan3.id,
            covenant_type="financial",
            covenant_name="Current Ratio",
            description="Maintain Current Ratio ≥ 1.5",
            threshold_value=Decimal("1.5"),
            threshold_operator="greater_or_equal",
            frequency="quarterly"
        )
        db.add(cov3_1)
        db.flush()

        for dt, val, status in [
            (q4, 1.6, "compliant"),
            (q3, 1.4, "breach"),
            (q2, 1.3, "breach"),
            (q1, 1.2, "breach")
        ]:
            db.add(CovenantMeasurement(
                covenant_id=cov3_1.id,
                measurement_date=dt,
                actual_value=Decimal(str(val)),
                status=status
            ))

        # Create breach alert
        alert3_1 = Alert(
            covenant_id=cov3_1.id,
            loan_agreement_id=loan3.id,
            alert_type="breach",
            severity="critical",
            title="Covenant Breach - Current Ratio Below Minimum",
            message="Current Ratio of 1.2 is below required minimum of 1.5. Immediate action required.",
            is_read=False
        )
        db.add(alert3_1)

        # RetailCo Covenant 2: Minimum Liquidity (BREACH)
        cov3_2 = Covenant(
            loan_agreement_id=loan3.id,
            covenant_type="financial",
            covenant_name="Minimum Cash Balance",
            description="Maintain minimum cash reserves of $1,000,000",
            threshold_value=Decimal("1000000"),
            threshold_operator="greater_or_equal",
            frequency="monthly"
        )
        db.add(cov3_2)
        db.flush()

        db.add(CovenantMeasurement(
            covenant_id=cov3_2.id,
            measurement_date=q1,
            actual_value=Decimal("750000"),
            status="breach"
        ))

        # Create breach alert
        alert3_2 = Alert(
            covenant_id=cov3_2.id,
            loan_agreement_id=loan3.id,
            alert_type="breach",
            severity="critical",
            title="Liquidity Covenant Breach",
            message="Cash balance of $750,000 is below required minimum of $1,000,000",
            is_read=False
        )
        db.add(alert3_2)

        print("   🚨 RetailCo: 2 covenants, 2 breach alerts")

        db.commit()

        print("\n" + "="*60)
        print("✅ DEMO DATA CREATED WITH CURRENT DATES!")
        print("="*60)
        print(f"\n📊 Summary:")
        print(f"   • 3 Loans created")
        print(f"   • 7 Covenants total (2 ESG)")
        print(f"   • Recent measurement dates: {q1} (most recent)")
        print(f"   • 3 Alerts (1 predictive, 2 breach)")
        print(f"\n🎯 Portfolio Status:")
        print(f"   ✅ TechCorp: COMPLIANT")
        print(f"   ⚠️  GreenTech: WARNING (DSCR declining)")
        print(f"   🚨 RetailCo: BREACH")
        print(f"\n🎬 Prediction will now show FUTURE date!")

    except Exception as e:
        db.rollback()
        print(f"\n❌ Error: {str(e)}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("="*60)
    print("CovenantIQ Demo Data Seed Script (FIXED DATES)")
    print("="*60)

    email = input("\nEnter your user email: ").strip()

    if not email:
        print("❌ Email is required")
        exit(1)

    print(f"\n🌱 Creating demo data for: {email}")
    print("This will DELETE existing data and create new data...")

    confirm = input("Continue? (yes/no): ").strip().lower()
    if confirm != 'yes':
        print("Cancelled")
        exit(0)

    seed_demo_data_fixed(email)
