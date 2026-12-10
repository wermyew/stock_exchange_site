import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

load_dotenv()

DB_PATH = os.getenv("DATABASE_URL")

engine = create_engine(DB_PATH)

SessionLocal = sessionmaker(bind=engine) # фабрика сессий


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()