"""
Create demo account in production database with ESG-linked loans.
Usage: python3 create_demo_prod.py
"""
import psycopg2
from psycopg2.extras import execute_values
from datetime import date, timedelta
import bcrypt
import uuid

# Production database connection
DATABASE_URL = "postgresql://postgres:awNZpfEFWbgiqdsnNbQDQnhnNyCtcWXK@nozomi.proxy.rlwy.net:14354/railway"

def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def create_demo_data():
    print("Connecting to production database...")
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor()
    
    try:
        # Check if demo user exists
        cur.execute("SELECT id FROM users WHERE email = 'demo@covenantiq.com'")
        existing_user = cur.fetchone()
        
        if existing_user:
            print("Demo user already exists!")
            user_id = existing_user[0]
        else:
            # Create demo user
            user_id = str(uuid.uuid4())
            hashed_pw = hash_password("demo123")
            
            cur.execute("""
                INSERT INTO users (id, email, hashed_password, full_name, company, role)
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (user_id, "demo@covenantiq.com", hashed_pw, "Demo User", "Demo Financial Corp", "admin"))
            print(f"✓ Created demo user: demo@covenantiq.com")
        
        # Sample ESG-linked loans
        loans = [
            {
                "id": str(uuid.uuid4()),
                "title": "Green Energy Corp - €15M Sustainability-Linked Loan",
                "borrower": "Green Energy Corporation",
                "amount": 15000000,
                "currency": "EUR",
                "orig_date": "2024-01-15",
                "mat_date": "2029-01-15",
                "covenants": [
                    ("esg", "Carbon Emissions Reduction", "Reduce Scope 1 & 2 emissions by 25% by 2026", 75, "less_or_equal", "carbon_emissions", "annual", 82),
                    ("esg", "Renewable Energy Capacity", "Maintain renewable energy capacity above 60%", 60, "greater_or_equal", "renewable_energy", "quarterly", 68),
                    ("financial", "Debt Service Coverage Ratio", "Maintain DSCR of at least 1.25x", 1.25, "greater_or_equal", None, "quarterly", 1.45),
                ]
            },
            {
                "id": str(uuid.uuid4()),
                "title": "EcoTech Manufacturing - €8M Green Facility",
                "borrower": "EcoTech Manufacturing Ltd",
                "amount": 8000000,
                "currency": "EUR",
                "orig_date": "2023-06-01",
                "mat_date": "2028-06-01",
                "covenants": [
                    ("esg", "Water Usage Efficiency", "Reduce water consumption per unit by 15%", 85, "less_or_equal", "water_usage", "semi-annual", 78),
                    ("esg", "Waste Recycling Rate", "Achieve 70% waste recycling rate", 70, "greater_or_equal", "waste_reduction", "annual", 74),
                    ("financial", "Total Leverage Ratio", "Total Debt to EBITDA not to exceed 3.5x", 3.5, "less_or_equal", None, "quarterly", 2.8),
                ]
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Diversity Leaders Inc - €5M Social Impact Loan",
                "borrower": "Diversity Leaders Inc",
                "amount": 5000000,
                "currency": "EUR",
                "orig_date": "2024-03-01",
                "mat_date": "2027-03-01",
                "covenants": [
                    ("esg", "Board Diversity Target", "Maintain at least 40% diverse board representation", 40, "greater_or_equal", "dei_metrics", "annual", 45),
                    ("financial", "Interest Coverage Ratio", "EBITDA to Interest Expense of at least 3.0x", 3.0, "greater_or_equal", None, "quarterly", 3.2),
                ]
            }
        ]
        
        print(f"\nCreating {len(loans)} demo loans...")
        
        for loan in loans:
            # Insert loan
            cur.execute("""
                INSERT INTO loan_agreements 
                (id, user_id, title, borrower_name, loan_amount, currency, origination_date, maturity_date, status, ai_extraction_status)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (loan["id"], user_id, loan["title"], loan["borrower"], loan["amount"], 
                  loan["currency"], loan["orig_date"], loan["mat_date"], "active", "completed"))
            print(f"  ✓ {loan['title']}")
            
            # Insert covenants
            for cov in loan["covenants"]:
                cov_id = str(uuid.uuid4())
                cov_type, name, desc, threshold, operator, esg_cat, freq, current_val = cov
                
                cur.execute("""
                    INSERT INTO covenants 
                    (id, loan_agreement_id, covenant_type, covenant_name, description, threshold_value, 
                     threshold_operator, esg_category, frequency, is_active)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (cov_id, loan["id"], cov_type, name, desc, threshold, operator, esg_cat, freq, True))
                
                # Add measurement
                status = determine_status(current_val, threshold, operator)
                distance = calculate_distance(current_val, threshold, operator)
                meas_date = date.today() - timedelta(days=15)
                
                cur.execute("""
                    INSERT INTO covenant_measurements
                    (id, covenant_id, measurement_date, actual_value, threshold_value, status, distance_to_breach, notes)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """, (str(uuid.uuid4()), cov_id, meas_date, current_val, threshold, status, distance, "Demo measurement"))
                
                # Create alert if breach or warning
                if status in ['breach', 'warning']:
                    severity = 'critical' if status == 'breach' else 'high'
                    alert_title = f"{'Covenant Breach' if status == 'breach' else 'Covenant Warning'}: {name}"
                    alert_message = f"Current value ({current_val}) {'breaches' if status == 'breach' else 'approaches'} threshold ({threshold})"
                    
                    cur.execute("""
                        INSERT INTO alerts
                        (id, covenant_id, loan_agreement_id, alert_type, severity, title, message, is_read, is_resolved, created_at)
                        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, NOW())
                    """, (str(uuid.uuid4()), cov_id, loan["id"], status, severity, alert_title, alert_message, False, False))
                    
                    print(f"      → {severity.upper()} alert created!")
                
                print(f"    • {name} ({cov_type})")
        
        conn.commit()
        print("\n✅ Demo data created successfully!")
        print("\n📧 Login credentials:")
        print("   Email: demo@covenantiq.com")
        print("   Password: demo123")
        print("\n🌿 ESG Features:")
        print("   • 3 sustainability-linked loans")
        print("   • 5 ESG covenants (carbon, renewable energy, DEI, water, waste)")
        print("   • 3 traditional financial covenants")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

def determine_status(actual, threshold, operator):
    if operator == "greater_or_equal":
        if actual >= threshold:
            return "compliant"
        elif actual >= threshold * 0.9:
            return "warning"
        else:
            return "breach"
    else:
        if actual <= threshold:
            return "compliant"
        elif actual <= threshold * 1.1:
            return "warning"
        else:
            return "breach"

def calculate_distance(actual, threshold, operator):
    if operator == "greater_or_equal":
        return float(actual - threshold)
    else:
        return float(threshold - actual)

if __name__ == "__main__":
    create_demo_data()
