import psycopg2
from psycopg2.extras import RealDictCursor

# Production database connection
DATABASE_URL = "postgresql://postgres:awNZpfEFWbgiqdsnNbQDQnhnNyCtcWXK@nozomi.proxy.rlwy.net:14354/railway"

def find_users():
    print(f"Connecting to database...")
    try:
        conn = psycopg2.connect(DATABASE_URL)
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        print("Querying users table...")
        cur.execute("SELECT id, email, full_name, company, role, created_at FROM users ORDER BY created_at DESC")
        users = cur.fetchall()
        
        print(f"\nFound {len(users)} users:")
        print("-" * 120)
        print(f"{'Email':<35} | {'Name':<25} | {'Company':<25} | {'Role':<10} | {'Created'}")
        print("-" * 120)
        
        for user in users:
            print(f"{user['email']:<35} | {user['full_name'] or '':<25} | {user['company'] or '':<25} | {user['role']:<10} | {user['created_at']}")
            
    except Exception as e:
        print(f"Error: {e}")
    finally:
        if 'cur' in locals(): cur.close()
        if 'conn' in locals(): conn.close()

if __name__ == "__main__":
    find_users()
