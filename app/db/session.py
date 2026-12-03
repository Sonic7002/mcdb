from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from typing import Generator
import os
from app.config import initialize_config

config = initialize_config()
DATABASE_URL = config["database"]["url"]
if not DATABASE_URL:
    raise RuntimeError("Database URL is missing")

engine = create_engine(DATABASE_URL, echo = False, future=True)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

def get_db() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
