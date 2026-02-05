from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
import os

class Base(DeclarativeBase):
    pass

def get_engine():
    db_url = os.getenv("DB_URL", "sqlite:///finance.db")
    return create_engine(db_url, future=True)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=get_engine())
