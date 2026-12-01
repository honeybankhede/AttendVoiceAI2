
from getpass import getpass

from app import app, db
from models import User


with app.app_context():

    print("\n=== AttendVoice AI Admin Setup ===\n")

    name = input("Admin full name: ").strip()
    email = input("Admin email: ").strip().lower()

    if not name or not email:
        print("Name and email are required.")
        raise SystemExit(1)

    if User.query.filter_by(email=email).first():
        print("An account with this email already exists.")
        raise SystemExit(1)

    password = getpass("Create admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if len(password) < 12:
        print("Password must be at least 12 characters.")
        raise SystemExit(1)

    if password != confirm_password:
        print("Passwords do not match.")
        raise SystemExit(1)

    admin = User(
        full_name=name,
        email=email,
        role="ADMIN",
        is_active=True
    )

    admin.set_password(password)

    try:
        db.session.add(admin)
        db.session.commit()

        print("\nAdmin account created successfully!")
        print("Email:", email)
        print("Role: ADMIN")

    except Exception:
        db.session.rollback()
        print("Could not create admin account.")
        raise
