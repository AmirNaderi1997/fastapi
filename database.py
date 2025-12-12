from sqlmodel import SQLModel, create_engine
from typing import Generator

sqlite_file_name = "portfolio.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=True, connect_args={"check_same_thread": False})

def get_session():
    from sqlmodel import Session
    with Session(engine) as session:
        yield session

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
