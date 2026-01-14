print("Importing modules...")
from app.database import SessionLocal
print("Modules imported. Starting reset...")
from app.models.user import User
from app.utils.security import get_password_hash
import sys

def reset_password(email="demo@covenantiq.com", new_password="password123"):
    print(f"Connecting to database to reset password for {email}...")
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.email == email).first()
        if not user:
            print(f"User {email} not found!")
            sys.exit(1)
            
        hashed_password = get_password_hash(new_password)
        user.hashed_password = hashed_password
        db.commit()
        print(f"Successfully reset password for {email}")
        
    except Exception as e:
        print(f"Error resetting password: {e}")
        db.rollback()
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    reset_password()
