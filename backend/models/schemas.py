from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from enum import Enum


class InteractionType(str, Enum):
    in_person = "in_person"
    phone = "phone"
    email = "email"
    virtual = "virtual"


class Sentiment(str, Enum):
    positive = "positive"
    neutral = "neutral"
    negative = "negative"


# HCP Schemas
class HCPBase(BaseModel):
    name: str
    specialization: Optional[str] = None
    hospital: Optional[str] = None
    city: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    npi_number: Optional[str] = None
    prescribing_level: Optional[str] = "medium"


class HCPCreate(HCPBase):
    pass


class HCPResponse(HCPBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


# Interaction Schemas
class InteractionBase(BaseModel):
    hcp_id: int
    rep_name: Optional[str] = "Field Rep"
    interaction_type: Optional[str] = "in_person"
    products_discussed: Optional[List[str]] = []
    discussion_summary: Optional[str] = None
    sentiment: Optional[str] = "neutral"
    concerns_raised: Optional[str] = None
    samples_provided: Optional[List[str]] = []
    follow_up_date: Optional[date] = None
    follow_up_notes: Optional[str] = None
    raw_notes: Optional[str] = None
    location: Optional[str] = None
    duration_minutes: Optional[int] = None


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    rep_name: Optional[str] = None
    interaction_type: Optional[str] = None
    products_discussed: Optional[List[str]] = None
    discussion_summary: Optional[str] = None
    sentiment: Optional[str] = None
    concerns_raised: Optional[str] = None
    samples_provided: Optional[List[str]] = None
    follow_up_date: Optional[date] = None
    follow_up_notes: Optional[str] = None
    raw_notes: Optional[str] = None
    location: Optional[str] = None
    duration_minutes: Optional[int] = None


class InteractionResponse(InteractionBase):
    id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    hcp: Optional[HCPResponse] = None

    class Config:
        from_attributes = True


# Chat Schemas
class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = "default"
    hcp_id: Optional[int] = None


class ChatResponse(BaseModel):
    reply: str
    tool_used: Optional[str] = None
    extracted_data: Optional[dict] = None
    interaction_id: Optional[int] = None


# Product Schemas
class ProductBase(BaseModel):
    name: str
    category: Optional[str] = None
    description: Optional[str] = None
    indication: Optional[str] = None


class ProductCreate(ProductBase):
    pass


class ProductResponse(ProductBase):
    id: int

    class Config:
        from_attributes = True
