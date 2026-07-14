from sqlalchemy import create_engine, Column, Integer, String, Text, Date, DateTime, ForeignKey, ARRAY, Enum
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from pydantic_settings import BaseSettings
import enum
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

# Robust fallback to SQLite if postgres configuration is not provided
if not DATABASE_URL or "postgresql://postgres:password" in DATABASE_URL:
    DATABASE_URL = "sqlite:///./crm_hcp.db"

connect_args = {}
if DATABASE_URL.startswith("sqlite"):
    connect_args = {"check_same_thread": False}

try:
    engine = create_engine(DATABASE_URL, connect_args=connect_args)
    # Test connection
    with engine.connect() as conn:
        pass
except Exception as e:
    print(f"[WARNING] Database connection to '{DATABASE_URL}' failed: {e}")
    print("[FALLBACK] Falling back to local SQLite database: crm_hcp.db")
    DATABASE_URL = "sqlite:///./crm_hcp.db"
    engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class InteractionTypeEnum(str, enum.Enum):
    in_person = "in_person"
    phone = "phone"
    email = "email"
    virtual = "virtual"


class SentimentEnum(str, enum.Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


class HCP(Base):
    __tablename__ = "hcps"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    specialization = Column(String(100))
    hospital = Column(String(255))
    city = Column(String(100))
    email = Column(String(255))
    phone = Column(String(50))
    npi_number = Column(String(20))
    prescribing_level = Column(String(20), default="medium")  # low, medium, high
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    interactions = relationship("Interaction", back_populates="hcp")


class Interaction(Base):
    __tablename__ = "interactions"

    id = Column(Integer, primary_key=True, index=True)
    hcp_id = Column(Integer, ForeignKey("hcps.id"), nullable=False)
    rep_name = Column(String(255), default="Field Rep")
    interaction_type = Column(String(50), default="in_person")
    products_discussed = Column(Text, default="[]")  # JSON string
    discussion_summary = Column(Text)
    sentiment = Column(String(20), default="neutral")
    concerns_raised = Column(Text)
    samples_provided = Column(Text, default="[]")  # JSON string
    follow_up_date = Column(Date)
    follow_up_notes = Column(Text)
    raw_notes = Column(Text)
    location = Column(String(255))
    duration_minutes = Column(Integer)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    hcp = relationship("HCP", back_populates="interactions")


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    category = Column(String(100))
    description = Column(Text)
    indication = Column(Text)
