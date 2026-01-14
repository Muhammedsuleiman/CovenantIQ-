from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

DATABASE_URL = "postgresql://postgres:awNZpfEFWbgiqdsnNbQDQnhnNyCtcWXK@nozomi.proxy.rlwy.net:14354/railway"

# Create engine
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def update_email(old_email, new_email):
    print("Creating session...")
    db = SessionLocal()
    try:
        print(f"Updating email from {old_email} to {new_email}...")
        sql = text("UPDATE users SET email = :new_email WHERE email = :old_email")
        result = db.execute(sql, {"new_email": new_email, "old_email": old_email})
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
    update_email("demo@covenantiq.com", "demo@coven.online")
