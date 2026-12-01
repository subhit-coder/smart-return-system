
from getpass import getpass

from pwdlib import PasswordHash
from sqlalchemy.orm import Session

from .database import SessionLocal, Base, engine
from .models import User

# Secure Argon2 password hashing
password_hash = PasswordHash.recommended()


def create_admin():

    Base.metadata.create_all(bind=engine)

    db: Session = SessionLocal()

    try:
        print("\n===== CREATE ADMIN ACCOUNT =====")

        name = input("Admin Name: ").strip()
        email = input("Admin Email: ").strip().lower()

        if not name or not email:
            print("Name and email are required.")
            return

        existing_user = db.query(User).filter(
            User.email == email
        ).first()

        if existing_user:
            print("This email is already registered.")
            return

        password = getpass("Admin Password: ")
        confirm_password = getpass("Confirm Password: ")

        if len(password) < 8:
            print("Password must be at least 8 characters.")
            return

        if password != confirm_password:
            print("Passwords do not match.")
            return

        admin = User(
            name=name,
            email=email,
            password_hash=password_hash.hash(password),
            role="admin"
        )

        db.add(admin)
        db.commit()

        print("\nAdmin account created successfully!")
        print("Email:", email)
        print("Role: admin")

    except Exception as e:
        db.rollback()
        print("Error:", e)

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()
