from sqlmodel import Session, select
from database import engine, create_db_and_tables
from models import User
from passlib.context import CryptContext

try:
    print("Creating tables...")
    create_db_and_tables()
    print("Tables created.")

    print("Checking if user exists...")
    with Session(engine) as session:
        user = session.exec(select(User).where(User.username == "debuguser")).first()
        if not user:
            print("Creating debug user...")
            pwd_context = CryptContext(schemes=["pbkdf2_sha256"], deprecated="auto")
            hashed = pwd_context.hash("debugpass")
            user = User(username="debuguser", password_hash=hashed)
            session.add(user)
            session.commit()
            print("User created successfully.")
        else:
            print("Debug user already exists.")

except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
