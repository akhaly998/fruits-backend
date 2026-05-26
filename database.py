"""
=============================================================================
 Database Setup — SQLite + SQLAlchemy
 Tables: users, analysis_history
=============================================================================
"""

from datetime import datetime

from sqlalchemy import (
    Column, DateTime, Float, Integer, String, Text, create_engine,
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker

import config


engine = create_engine(config.DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(120), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class AnalysisHistory(Base):
    __tablename__ = "analysis_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True, nullable=False)
    image_filename = Column(String(255), default="")
    produce_type = Column(String(50), default="")
    freshness_grade = Column(String(50), default="")
    freshness_score = Column(Integer, default=0)
    confidence = Column(Float, default=0.0)
    base_price = Column(Float, default=0.0)
    final_price = Column(Float, default=0.0)
    discount_percent = Column(Float, default=0.0)
    action = Column(String(50), default="")
    color_description = Column(Text, default="")
    texture_description = Column(Text, default="")
    defects_found = Column(Text, default="")
    reasoning = Column(Text, default="")
    latency_ms = Column(Float, default=0.0)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    """Create all tables."""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency that yields a DB session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
