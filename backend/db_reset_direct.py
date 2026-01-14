from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://postgres:awNZpfEFWbgiqdsnNbQDQnhnNyCtcWXK@nozomi.proxy.rlwy.net:14354/railway"

# Create engine
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def reset_password(email, hashed_password):
    print("Creating session...")
    db = SessionLocal()
    try:
        print(f"Executing update for {email}...")
        # Use raw SQL to avoid model import issues
        sql = text("UPDATE users SET hashed_password = :hashed_password WHERE email = :email")
        result = db.execute(sql, {"hashed_password": hashed_password, "email": email})
        print("Committing...")
        db.commit()
        print(f"Update executed. Rows affected: {result.rowcount}")
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        print("Closing session...")
        db.close()
        print("Done.")

if __name__ == "__main__":
    reset_password("demo@covenantiq.com", "$2a$12$anRX/zV3Gdt1DLMTpIQZSeUgwD0x5Ln4.5HV.PH6hMogjF0Ye6cHG")
