"""
=============================================================================
 Pydantic Schemas — Request / Response models for the API
=============================================================================
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr


# == Auth ======================================================================

class RegisterRequest(BaseModel):
    username: str
    email: str
    password: str


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: str


# == Analysis ==================================================================

class FreshnessResult(BaseModel):
    produce_type: str
    freshness_grade: str
    freshness_score: int
    confidence: float
    color_description: str
    texture_description: str
    defects_found: str
    reasoning: str


class PricingResult(BaseModel):
    produce_type: str
    freshness_grade: str
    freshness_score: int
    base_price: float
    discount_percent: float
    final_price: float
    action: str
    price_label: str


class AnalysisResponse(BaseModel):
    freshness: FreshnessResult
    pricing: PricingResult
    latency_ms: float


# == History ===================================================================

class HistoryItem(BaseModel):
    id: int
    produce_type: str
    freshness_grade: str
    freshness_score: int
    confidence: float
    base_price: float
    final_price: float
    discount_percent: float
    action: str
    color_description: str
    texture_description: str
    defects_found: str
    reasoning: str
    latency_ms: float
    created_at: datetime

    class Config:
        from_attributes = True


class HistoryResponse(BaseModel):
    total: int
    items: list[HistoryItem]
