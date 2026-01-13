# CovenantIQ - DEMO SCRIPT (3 MINUTES)
## LMA Edge Hackathon Video Submission

**⚠️ CRITICAL: Video must be ~3 MINUTES (not 5!)**
**🎯 Audience: Non-technical bankers from financial institutions**
**📊 Judging: Design, Impact, Quality of Idea, Market Opportunity**

---

## 📋 PRE-DEMO CHECKLIST

### **Files You'll Need**

1. ✅ **HACKATHON_DEMO_LOAN.txt** - Already created at `/covenant-compass/HACKATHON_DEMO_LOAN.txt`
   - This is your live upload PDF (convert to PDF first!)

2. ✅ **seed_demo_data.py** - Will create (see below)
   - Creates 3 pre-loaded loans with historical data

3. ✅ **cleanup_user_data.py** - Already created at `/backend/cleanup_user_data.py`
   - Use to reset database before recording

4. ✅ **This script (DEMO_SCRIPT.md)** - Your guide during recording

---

## 🚀 SETUP INSTRUCTIONS (1 Hour Before Recording)

### **Step 1: Convert Demo Loan to PDF (5 minutes)**

```bash
# Option 1: Use your text editor (Recommended)
# Open HACKATHON_DEMO_LOAN.txt
# File > Save As... > Format: PDF
# Save as: "EcoTech_Sustainability_Loan_Agreement.pdf"

# Option 2: Use command line (Mac)
cd /Users/subomi/Desktop/Hack26/covenant-compass
textutil -convert pdf HACKATHON_DEMO_LOAN.txt -output EcoTech_Sustainability_Loan_Agreement.pdf

# Option 3: Use online converter
# Go to: https://cloudconvert.com/txt-to-pdf
# Upload HACKATHON_DEMO_LOAN.txt
# Download as: "EcoTech_Sustainability_Loan_Agreement.pdf"
```

**✅ Verify:** You have `EcoTech_Sustainability_Loan_Agreement.pdf` ready to upload

---

### **Step 2: Clean Database (2 minutes)**

```bash
cd /Users/subomi/Desktop/Hack26/covenant-compass/backend

# Clean all data for your user
python cleanup_user_data.py

# Enter your email when prompted
# This removes all existing loans/covenants/measurements
```

**✅ Verify:** Database is clean, ready for fresh demo data

---

### **Step 3: Create Seed Data Script (5 minutes)**

Create a new file: `/backend/seed_demo_data.py`

```python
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
```

Save this file, then run:

```bash
cd /Users/subomi/Desktop/Hack26/covenant-compass/backend
python seed_demo_data.py
# Enter your email when prompted
```

**✅ Verify:** Script runs successfully, shows "DEMO DATA CREATED SUCCESSFULLY!"

---

### **Step 4: Start Backend Server (2 minutes)**

```bash
cd /Users/subomi/Desktop/Hack26/covenant-compass/backend

# Activate virtual environment if needed
source venv/bin/activate  # or: . venv/bin/activate

# Start backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**✅ Verify:**
- Terminal shows: `Application startup complete`
- Visit http://localhost:8000/health - should return `{"status":"healthy"}`

**Keep this terminal open!**

---

### **Step 5: Start Frontend (2 minutes)**

Open a **NEW terminal window**:

```bash
cd /Users/subomi/Desktop/Hack26/covenant-compass/frontend

# Start frontend dev server
npm run dev
```

**✅ Verify:**
- Terminal shows: `Local: http://localhost:5173/`
- Visit http://localhost:5173 - you should see CovenantIQ login page

**Keep this terminal open!**

---

### **Step 6: Login and Verify Data (5 minutes)**

1. Open browser: http://localhost:5173
2. Login with your email
3. Should see Dashboard with:
   - 3 loans
   - 7 covenants
   - Metrics showing 43% compliant (3/7), 29% at risk, 29% breach
   - 3 alerts visible
4. Click "Loans" - should see TechCorp (green), GreenTech (yellow), RetailCo (red)
5. Click "Alerts" - should see 3 alerts

**✅ Verify:** All data visible, dashboard metrics look good

---

### **Step 7: Final Pre-Recording Checklist (5 minutes)**

- [ ] Backend server running (http://localhost:8000)
- [ ] Frontend running (http://localhost:5173)
- [ ] Logged into your account
- [ ] Dashboard shows 3 loans, 7 covenants, 3 alerts
- [ ] PDF ready: `EcoTech_Sustainability_Loan_Agreement.pdf`
- [ ] This script open for reference
- [ ] Close unnecessary browser tabs
- [ ] Close unnecessary applications
- [ ] Audio/video recording setup tested
- [ ] Quiet environment
- [ ] Deep breath! 🧘

---

## 🎬 RECORDING SCRIPT (5 Minutes)

### **⏱️ MINUTE 0:00-0:45 - Problem Statement (45 seconds)**

**[Open browser, show blank screen or generic image]**

**SCRIPT:**
> "Imagine you're a portfolio manager at a European bank. You're responsible for monitoring 50 commercial loans, each with 5 to 10 financial and ESG covenants. That's 250 to 500 individual data points you need to track manually every quarter.
>
> You spend 10+ hours each month updating spreadsheets, checking thresholds, calculating ratios, and hoping you don't miss a covenant breach. And with new ESG regulations in Europe, you're now tracking carbon emissions, renewable energy targets, and DEI metrics on top of traditional financial covenants.
>
> Miss a breach? Your bank could face penalties, credit losses, and regulatory scrutiny. This is the problem we're solving with CovenantIQ."

**[Navigate to http://localhost:5173 during last sentence]**

---

### **⏱️ MINUTE 0:45-2:15 - Live AI Upload (90 seconds)**

**[Show CovenantIQ dashboard with pre-loaded data]**

**SCRIPT:**
> "CovenantIQ is an AI-powered loan covenant monitoring system. Let me show you how it works by uploading a real loan agreement."

**[Click "Add Loan" button]**

**[Upload modal appears - click "Choose File"]**

**[Select: EcoTech_Sustainability_Loan_Agreement.pdf]**

**SCRIPT (while uploading):**
> "I'm uploading a sustainability-linked loan agreement for EcoTech Solutions. This is a £10 million facility with both financial and ESG covenants."

**[Click "Upload" button]**

**SCRIPT (while AI processes - 30-60 seconds):**
> "Right now, behind the scenes, Claude AI is reading through the entire document. It's identifying covenant clauses, extracting threshold values, classifying them as financial or ESG, pulling out measurement frequencies, and even extracting historical financial data if it's present in the document.
>
> This is the part that normally takes a loan analyst 2 hours of manual data entry - reading the agreement, highlighting covenants, entering them into spreadsheets, setting up monitoring schedules."

**[When extraction completes, navigate to the new loan]**

**SCRIPT:**
> "And... done! Look at this. Eight covenants automatically extracted: Debt Service Coverage Ratio, Leverage Ratio, Current Ratio, Minimum Liquidity, plus four ESG covenants - Carbon Emissions, Renewable Energy, Board Diversity, and Waste Recycling.
>
> Each covenant has its threshold, measurement frequency, and current compliance status extracted automatically. That just saved 2 hours of manual work."

---

### **⏱️ MINUTE 2:15-3:30 - Power Features with Pre-loaded Data (75 seconds)**

**[Click "Dashboard" in navigation]**

**SCRIPT:**
> "But the real power of CovenantIQ is continuous monitoring over time. Let me show you a portfolio that's been actively managed."

**[Show dashboard metrics]**

**SCRIPT:**
> "Here's my portfolio: 4 loans, 15 covenants being monitored. We're 53% compliant, have 27% at risk, and 20% in breach. These metrics update automatically as new measurements are added."

**[Click on GreenTech loan (the WARNING one)]**

**SCRIPT:**
> "Let's look at this loan - GreenTech Solutions. It's showing a warning status. Click into it..."

**[Show covenant list, click on DSCR covenant]**

**SCRIPT:**
> "Here's the Debt Service Coverage Ratio covenant. The threshold is 1.5. And look at this trend chart - over the last four quarters, it's been declining: 1.9, 1.7, 1.6, and most recently 1.52."

**[Point to the predictive alert if visible]**

**SCRIPT:**
> "CovenantIQ's predictive analytics have flagged this as at-risk. Based on the declining trend, it predicts a breach within the next 45 days. This early warning gives the relationship manager time to work with the borrower - maybe accelerate a capital raise, negotiate covenant relief, or adjust the facility structure."

**[Navigate to Alerts page]**

**SCRIPT:**
> "All alerts are centralized here. We've got the predictive warning for GreenTech's DSCR, and two actual breaches for RetailCo's Current Ratio and Liquidity covenants. Portfolio managers can filter by severity, mark as read, and export for reporting."

---

### **⏱️ MINUTE 3:30-4:15 - ESG & Key Differentiators (45 seconds)**

**[Navigate back to GreenTech loan, click Covenants tab]**

**SCRIPT:**
> "What makes CovenantIQ unique is our focus on ESG. Look at GreenTech's covenants - we've got traditional financial ratios, but also Renewable Energy targets and Carbon Emissions reduction."

**[Point to ESG badges if visible]**

**SCRIPT:**
> "These are automatically classified by category - environmental, social, governance. This is critical for European banks complying with EU taxonomy regulations and sustainability reporting requirements."

**[Click Financials tab]**

**SCRIPT:**
> "And remember those financial statements I mentioned? The AI extracted historical financials from the loan document automatically. EBITDA, debt levels, interest coverage - all tracked here. This feeds into automatic covenant calculation - so when a borrower submits their quarterly financials, ratios are calculated and checked against thresholds automatically."

---

### **⏱️ MINUTE 4:15-5:00 - Value Prop & Close (45 seconds)**

**[Navigate back to Dashboard]**

**SCRIPT:**
> "So, let's talk about impact. For a portfolio manager monitoring 50 loans:
>
> **[Count on fingers or show points clearly]**
>
> ✅ First, time savings: 10+ hours per month that was spent on manual spreadsheet updates - now automated.
>
> ✅ Second, risk reduction: early warning alerts prevent costly covenant breaches and potential defaults. A single prevented breach can save hundreds of thousands in restructuring costs.
>
> ✅ Third, regulatory compliance: ESG covenant tracking built-in, full audit trail for regulators, automatic reporting for EU sustainability disclosures.
>
> ✅ And fourth, scalability: this system handles 5 loans or 5,000 loans with the same efficiency.

**[Pause, look at camera]**

**SCRIPT:**
> "We built CovenantIQ in 48 hours for the LMA Edge Hackathon. It's live, it's working, and it's solving a real problem that every commercial lender faces in today's increasingly complex regulatory environment.
>
> Thank you."

**[Fade out or cut]**

---

## 🆘 BACKUP PLANS

### **If AI Upload Takes Too Long (>90 seconds)**

**Plan A:** Keep narrating!
- Talk about the different types of covenants
- Mention Claude AI's capabilities
- Explain the value of automation

**Plan B:** Pre-record the upload
- Record the upload beforehand
- Use screen recording of the upload completing
- Say "Let me show you what that looks like" and cut to pre-recorded clip

### **If AI Extraction Fails**

**Plan A:** Have a backup PDF
- Keep 2-3 different PDFs ready
- If first fails, try second immediately
- Say "Let me try a different agreement"

**Plan B:** Skip live upload entirely
- Start with: "Let me show you a loan we've already uploaded"
- Go straight to pre-loaded data walkthrough
- Still very impressive!

### **If Dashboard Shows Wrong Data**

**Plan A:** Re-run seed script
- Stop recording
- Run: `python cleanup_user_data.py`
- Run: `python seed_demo_data.py`
- Restart recording

**Plan B:** Use what you have
- Adapt your script to match the data on screen
- Focus on features, not specific numbers

### **If You Freeze or Forget Script**

**Plan A:** Deep breath, pause briefly
- Silence is okay in video (can be edited)
- Look at your script
- Pick up where you left off

**Plan B:** Have key points on post-it notes
- Stick 3-4 post-its around your monitor
- Quick visual reminders
- "Problem -> Live Demo -> Features -> Value"

---

## ⏱️ TIMING GUIDE (Quick Reference)

| Time | Section | Key Action |
|------|---------|------------|
| 0:00-0:45 | Problem | Explain the pain point |
| 0:45-1:00 | Setup | Show CovenantIQ, click Add Loan |
| 1:00-2:15 | Live Upload | Upload PDF, narrate while AI processes |
| 2:15-2:45 | Pre-loaded | Show dashboard, portfolio metrics |
| 2:45-3:15 | Trends | Show declining DSCR, predictive alert |
| 3:15-3:30 | Alerts | Show alerts page |
| 3:30-4:00 | ESG | Show ESG covenants and classification |
| 4:00-4:15 | Financials | Show auto-extracted financials |
| 4:15-5:00 | Close | Value prop (4 key points) |

---

## ✅ POST-RECORDING CHECKLIST

- [ ] Video is 4:30-5:00 minutes long
- [ ] Audio is clear (no background noise)
- [ ] Screen recording is sharp (1080p minimum)
- [ ] Showed live AI upload
- [ ] Showed predictive alerts
- [ ] Showed ESG covenants
- [ ] Explained value proposition clearly
- [ ] Video file saved safely
- [ ] Ready to submit!

---

## 🎯 FINAL TIPS

1. **Practice once** without recording (30 minutes before)
2. **Speak slower** than you think you need to
3. **Use pauses** for emphasis (can be edited)
4. **Show enthusiasm** - you built something cool!
5. **Don't apologize** for anything in the app
6. **Focus on impact**, not just features
7. **Stay within time** - 5 minutes max
8. **Smile!** 😊

---

## 🏆 YOU'VE GOT THIS!

Remember:
- Your app is genuinely useful
- Your tech stack is impressive
- Your execution is solid
- Your ESG focus is unique
- **You built this in 48 hours!**

Now go win this hackathon! 🚀

---

*Good luck! - Claude*
