from pydantic import BaseModel, Field
from typing import Optional, List
from enum import Enum


class AnalysisRequest(BaseModel):
    """Request to analyze niche/product"""
    niche: str = Field(..., min_length=3, max_length=255)
    product: str = Field(..., min_length=3, max_length=255)
    target_country: str = Field(default="Brasil")


class IntentEnum(str, Enum):
    INFORMATIONAL = "informational"
    COMMERCIAL = "commercial"
    TRANSACTIONAL = "transactional"


class KeywordResponse(BaseModel):
    """Single keyword result"""
    keyword: str
    source: str
    intent: str
    pain_score: int
    money_score: int
    traffic_score: int
    recommended_title: Optional[str]
    recommended_type: Optional[str]
    recommended_cta: Optional[str]
    search_volume: Optional[int]
    competition: Optional[str]

    class Config:
        from_attributes = True


class AnalysisResponse(BaseModel):
    """Analysis result"""
    id: str
    project_id: str
    status: str
    total_keywords: int
    keywords: List[KeywordResponse]

    class Config:
        from_attributes = True


class AnalysisStatusResponse(BaseModel):
    """Analysis status check"""
    id: str
    status: str
    total_keywords: int
    progress_percent: int
