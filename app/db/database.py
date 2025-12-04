# app/db/database.py

from sqlalchemy.orm import declarative_base, sessionmaker
from sqlalchemy import create_engine

# Hardcode SQLite for now
DATABASE_URL = "sqlite:///./dev.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()
