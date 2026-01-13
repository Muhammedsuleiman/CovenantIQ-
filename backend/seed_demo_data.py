"""
Seed script for hackathon demo
Creates 3 loans with realistic data showing different scenarios
"""
import os
import sys
from datetime import date, datetime, timedelta
from decimal import Decimal

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy.orm import Session
from app.database import SessionLocal, engine
from app.models.loan_agreement import LoanAgreement
from app.models.covenant import Covenant
from app.models.covenant_measurement import CovenantMeasurement
from app.models.borrower_financials import BorrowerFinancial
from app.models.alert import Alert

def seed_demo_data(user_email: str):
    """Create demo data for hackathon presentation"""
    db = SessionLocal()

    # Get user by email
    from app.models.user import User
    user = db.query(User).filter(User.email == user_email).first()
    if not user:
        print(f"❌ User not found: {user_email}")
        return

    print(f"✅ Creating demo data for user: {user.email}")

    try:
        # ========================================
        # LOAN 1: TechCorp - COMPLIANT (All Green)
        # ========================================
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

        # Add financials for loan1 (4 quarters of strong performance)
        financials1 = [
            {"period": date(2024, 3, 31), "revenue": 45000000, "ebitda": 8500000, "debt": 25000000, "assets": 65000000},
            {"period": date(2024, 6, 30), "revenue": 47000000, "ebitda": 9000000, "debt": 24000000, "assets": 67000000},
            {"period": date(2024, 9, 30), "revenue": 48500000, "ebitda": 9200000, "debt": 23500000, "assets": 68000000},
            {"period": date(2024, 12, 31), "revenue": 50000000, "ebitda": 9800000, "debt": 23000000, "assets": 70000000},
        ]
        for fin in financials1:
            db.add(BorrowerFinancial(
                loan_agreement_id=loan1.id,
                reporting_period=fin["period"],
                revenue=fin["revenue"],
                ebitda=fin["ebitda"],
                total_debt=fin["debt"],
                total_assets=fin["assets"]
            ))

        # Covenant 1.1: DSCR (Compliant)
        cov1_1 = Covenant(
            loan_agreement_id=loan1.id,
            covenant_type="financial",
            name="Debt Service Coverage Ratio",
            description="Maintain DSCR of at least 2.0x",
            threshold_value=Decimal("2.0"),
            threshold_operator="greater_or_equal",
            measurement_frequency="quarterly",
            status="compliant"
        )
        db.add(cov1_1)
        db.flush()

        # Add measurements for DSCR (consistently above threshold)
        measurements1_1 = [
            (date(2024, 3, 31), 2.4),
            (date(2024, 6, 30), 2.5),
            (date(2024, 9, 30), 2.6),
            (date(2024, 12, 31), 2.7),
        ]
        for mdate, mvalue in measurements1_1:
            db.add(CovenantMeasurement(
                covenant_id=cov1_1.id,
                measurement_date=mdate,
                actual_value=Decimal(str(mvalue)),
                status="compliant"
            ))

        # Covenant 1.2: Leverage Ratio (Compliant)
        cov1_2 = Covenant(
            loan_agreement_id=loan1.id,
            covenant_type="financial",
            name="Total Leverage Ratio",
            description="Total Debt / EBITDA not to exceed 3.0x",
            threshold_value=Decimal("3.0"),
            threshold_operator="less_or_equal",
            measurement_frequency="quarterly",
            status="compliant"
        )
        db.add(cov1_2)
        db.flush()

        measurements1_2 = [
            (date(2024, 3, 31), 2.9),
            (date(2024, 6, 30), 2.7),
            (date(2024, 9, 30), 2.6),
            (date(2024, 12, 31), 2.3),
        ]
        for mdate, mvalue in measurements1_2:
            db.add(CovenantMeasurement(
                covenant_id=cov1_2.id,
                measurement_date=mdate,
                actual_value=Decimal(str(mvalue)),
                status="compliant"
            ))

        print("   ✅ TechCorp: 2 covenants, 8 measurements, all compliant")

        # ========================================
        # LOAN 2: GreenTech - WARNING (Approaching Thresholds)
        # ========================================
        print("\n⚠️  Creating Loan 2: GreenTech Solutions (WARNING)")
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

        # Add financials for loan2 (declining performance)
        financials2 = [
            {"period": date(2024, 3, 31), "revenue": 28000000, "ebitda": 4200000, "debt": 15000000, "assets": 32000000},
            {"period": date(2024, 6, 30), "revenue": 27000000, "ebitda": 3800000, "debt": 15200000, "assets": 31000000},
            {"period": date(2024, 9, 30), "revenue": 26500000, "ebitda": 3500000, "debt": 15500000, "assets": 30500000},
            {"period": date(2024, 12, 31), "revenue": 26000000, "ebitda": 3200000, "debt": 15800000, "assets": 30000000},
        ]
        for fin in financials2:
            db.add(BorrowerFinancial(
                loan_agreement_id=loan2.id,
                reporting_period=fin["period"],
                revenue=fin["revenue"],
                ebitda=fin["ebitda"],
                total_debt=fin["debt"],
                total_assets=fin["assets"]
            ))

        # Covenant 2.1: DSCR (Warning - declining trend)
        cov2_1 = Covenant(
            loan_agreement_id=loan2.id,
            covenant_type="financial",
            name="Debt Service Coverage Ratio",
            description="Maintain DSCR of at least 1.5x",
            threshold_value=Decimal("1.5"),
            threshold_operator="greater_or_equal",
            measurement_frequency="quarterly",
            status="warning"
        )
        db.add(cov2_1)
        db.flush()

        # Measurements showing declining trend approaching threshold
        measurements2_1 = [
            (date(2024, 3, 31), 1.9),
            (date(2024, 6, 30), 1.7),
            (date(2024, 9, 30), 1.6),
            (date(2024, 12, 31), 1.52),
        ]
        for mdate, mvalue in measurements2_1:
            status = "warning" if mvalue < 1.6 else "compliant"
            db.add(CovenantMeasurement(
                covenant_id=cov2_1.id,
                measurement_date=mdate,
                actual_value=Decimal(str(mvalue)),
                status=status
            ))

        # Create predictive alert for DSCR
        alert2_1 = Alert(
            user_id=user.id,
            covenant_id=cov2_1.id,
            loan_agreement_id=loan2.id,
            alert_type="predictive",
            severity="warning",
            title="Predicted Covenant Breach - DSCR Declining",
            message="Based on declining trend, DSCR predicted to breach threshold within 45 days",
            is_read=False
        )
        db.add(alert2_1)

        # Covenant 2.2: Renewable Energy % (ESG - Warning)
        cov2_2 = Covenant(
            loan_agreement_id=loan2.id,
            covenant_type="esg_environmental",
            name="Renewable Energy Target",
            description="Maintain at least 50% renewable energy usage",
            threshold_value=Decimal("50"),
            threshold_operator="greater_or_equal",
            measurement_frequency="quarterly",
            status="warning",
            esg_category="environmental"
        )
        db.add(cov2_2)
        db.flush()

        measurements2_2 = [
            (date(2024, 3, 31), 55),
            (date(2024, 6, 30), 53),
            (date(2024, 9, 30), 51),
            (date(2024, 12, 31), 52),
        ]
        for mdate, mvalue in measurements2_2:
            status = "warning" if mvalue < 53 else "compliant"
            db.add(CovenantMeasurement(
                covenant_id=cov2_2.id,
                measurement_date=mdate,
                actual_value=Decimal(str(mvalue)),
                status=status
            ))

        # Covenant 2.3: Carbon Emissions (ESG - Compliant)
        cov2_3 = Covenant(
            loan_agreement_id=loan2.id,
            covenant_type="esg_environmental",
            name="Carbon Emissions Reduction",
            description="Reduce emissions to ≤3,500 tonnes CO2e by 2026",
            threshold_value=Decimal("3500"),
            threshold_operator="less_or_equal",
            measurement_frequency="annually",
            status="compliant",
            esg_category="environmental"
        )
        db.add(cov2_3)
        db.flush()

        db.add(CovenantMeasurement(
            covenant_id=cov2_3.id,
            measurement_date=date(2024, 12, 31),
            actual_value=Decimal("4200"),
            status="compliant"
        ))

        print("   ⚠️  GreenTech: 3 covenants (2 ESG), 9 measurements, 1 predictive alert")

        # ========================================
        # LOAN 3: RetailCo - BREACH (Multiple Violations)
        # ========================================
        print("\n🚨 Creating Loan 3: RetailCo Enterprises (BREACH)")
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

        # Add financials for loan3 (poor performance)
        financials3 = [
            {"period": date(2024, 3, 31), "revenue": 12000000, "ebitda": 800000, "debt": 9500000, "assets": 15000000},
            {"period": date(2024, 6, 30), "revenue": 11500000, "ebitda": 600000, "debt": 10000000, "assets": 14500000},
            {"period": date(2024, 9, 30), "revenue": 11000000, "ebitda": 400000, "debt": 10500000, "assets": 14000000},
            {"period": date(2024, 12, 31), "revenue": 10500000, "ebitda": 200000, "debt": 11000000, "assets": 13500000},
        ]
        for fin in financials3:
            db.add(BorrowerFinancial(
                loan_agreement_id=loan3.id,
                reporting_period=fin["period"],
                revenue=fin["revenue"],
                ebitda=fin["ebitda"],
                total_debt=fin["debt"],
                total_assets=fin["assets"]
            ))

        # Covenant 3.1: Current Ratio (BREACH)
        cov3_1 = Covenant(
            loan_agreement_id=loan3.id,
            covenant_type="financial",
            name="Current Ratio",
            description="Maintain Current Ratio ≥ 1.5",
            threshold_value=Decimal("1.5"),
            threshold_operator="greater_or_equal",
            measurement_frequency="quarterly",
            status="breach"
        )
        db.add(cov3_1)
        db.flush()

        measurements3_1 = [
            (date(2024, 3, 31), 1.6),
            (date(2024, 6, 30), 1.4),
            (date(2024, 9, 30), 1.3),
            (date(2024, 12, 31), 1.2),
        ]
        for mdate, mvalue in measurements3_1:
            status = "breach" if mvalue < 1.5 else "compliant"
            db.add(CovenantMeasurement(
                covenant_id=cov3_1.id,
                measurement_date=mdate,
                actual_value=Decimal(str(mvalue)),
                status=status
            ))

        # Create breach alert
        alert3_1 = Alert(
            user_id=user.id,
            covenant_id=cov3_1.id,
            loan_agreement_id=loan3.id,
            alert_type="breach",
            severity="critical",
            title="Covenant Breach - Current Ratio Below Minimum",
            message="Current Ratio of 1.2 is below required minimum of 1.5. Immediate action required.",
            is_read=False
        )
        db.add(alert3_1)

        # Covenant 3.2: Minimum Liquidity (BREACH)
        cov3_2 = Covenant(
            loan_agreement_id=loan3.id,
            covenant_type="financial",
            name="Minimum Cash Balance",
            description="Maintain minimum cash reserves of $1,000,000",
            threshold_value=Decimal("1000000"),
            threshold_operator="greater_or_equal",
            measurement_frequency="monthly",
            status="breach"
        )
        db.add(cov3_2)
        db.flush()

        db.add(CovenantMeasurement(
            covenant_id=cov3_2.id,
            measurement_date=date(2024, 12, 31),
            actual_value=Decimal("750000"),
            status="breach"
        ))

        # Create breach alert
        alert3_2 = Alert(
            user_id=user.id,
            covenant_id=cov3_2.id,
            loan_agreement_id=loan3.id,
            alert_type="breach",
            severity="critical",
            title="Liquidity Covenant Breach",
            message="Cash balance of $750,000 is below required minimum of $1,000,000",
            is_read=False
        )
        db.add(alert3_2)

        print("   🚨 RetailCo: 2 covenants, 5 measurements, 2 breach alerts")

        # Commit all changes
        db.commit()

        print("\n" + "="*60)
        print("✅ DEMO DATA CREATED SUCCESSFULLY!")
        print("="*60)
        print(f"\n📊 Summary:")
        print(f"   • 3 Loans created")
        print(f"   • 7 Covenants total (2 ESG)")
        print(f"   • 22 Measurements")
        print(f"   • 3 Alerts (1 predictive, 2 breach)")
        print(f"   • 12 Financial records")
        print(f"\n🎯 Portfolio Status:")
        print(f"   ✅ TechCorp: COMPLIANT")
        print(f"   ⚠️  GreenTech: WARNING")
        print(f"   🚨 RetailCo: BREACH")
        print(f"\n🎬 Ready for demo recording!")

    except Exception as e:
        db.rollback()
        print(f"\n❌ Error creating demo data: {str(e)}")
        raise
    finally:
        db.close()

if __name__ == "__main__":
    print("="*60)
    print("CovenantIQ Demo Data Seed Script")
    print("="*60)

    email = input("\nEnter your user email: ").strip()

    if not email:
        print("❌ Email is required")
        exit(1)

    print(f"\n🌱 Creating demo data for: {email}")
    print("This will take ~10 seconds...")

    seed_demo_data(email)
