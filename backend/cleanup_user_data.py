"""
Clean up all loan data for a specific user
Usage: python3 cleanup_user_data.py
"""
import psycopg2
from psycopg2.extras import RealDictCursor

# Production database connection
DATABASE_URL = "postgresql://postgres:awNZpfEFWbgiqdsnNbQDQnhnNyCtcWXK@nozomi.proxy.rlwy.net:14354/railway"
USER_EMAIL = "dolagoke21@gmail.com"

def cleanup_user_data():
    print(f"Connecting to production database...")
    conn = psycopg2.connect(DATABASE_URL)
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    try:
        # Find user
        cur.execute("SELECT id, email, full_name FROM users WHERE email = %s", (USER_EMAIL,))
        user = cur.fetchone()
        
        if not user:
            print(f"❌ User not found: {USER_EMAIL}")
            return
        
        user_id = user['id']
        print(f"\n✓ Found user: {user['full_name']} ({user['email']})")
        print(f"  User ID: {user_id}")
        
        # Count existing data
        cur.execute("SELECT COUNT(*) as count FROM loan_agreements WHERE user_id = %s", (user_id,))
        loan_count = cur.fetchone()['count']
        
        cur.execute("""
            SELECT COUNT(*) as count FROM covenants c
            JOIN loan_agreements l ON c.loan_agreement_id = l.id
            WHERE l.user_id = %s
        """, (user_id,))
        covenant_count = cur.fetchone()['count']
        
        cur.execute("""
            SELECT COUNT(*) as count FROM alerts a
            JOIN loan_agreements l ON a.loan_agreement_id = l.id  
            WHERE l.user_id = %s
        """, (user_id,))
        alert_count = cur.fetchone()['count']
        
        cur.execute("""
            SELECT COUNT(*) as count FROM covenant_measurements cm
            JOIN covenants c ON cm.covenant_id = c.id
            JOIN loan_agreements l ON c.loan_agreement_id = l.id
            WHERE l.user_id = %s
        """, (user_id,))
        measurement_count = cur.fetchone()['count']
        
        print(f"\n📊 Current data for this user:")
        print(f"  Loans: {loan_count}")
        print(f"  Covenants: {covenant_count}")
        print(f"  Measurements: {measurement_count}")
        print(f"  Alerts: {alert_count}")
        
        if loan_count == 0:
            print("\n✓ No data to delete!")
            return
        
        # Delete all loan agreements (cascades to covenants, measurements, alerts)
        print(f"\n🗑️  Deleting all data...")
        cur.execute("DELETE FROM loan_agreements WHERE user_id = %s", (user_id,))
        deleted_count = cur.rowcount
        
        conn.commit()
        
        print(f"\n✅ Successfully deleted {deleted_count} loan agreement(s)")
        print(f"   (All related covenants, measurements, and alerts were also deleted)")
        
        # Verify deletion
        cur.execute("SELECT COUNT(*) as count FROM loan_agreements WHERE user_id = %s", (user_id,))
        remaining = cur.fetchone()['count']
        print(f"\n✓ Remaining loans for this user: {remaining}")
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()

if __name__ == "__main__":
    cleanup_user_data()
