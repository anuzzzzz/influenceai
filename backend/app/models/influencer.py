"""Influencer models — request/response schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class InfluencerResponse(BaseModel):
    id: UUID
    source_id: Optional[str] = None
    source: Optional[str] = None
    name: Optional[str] = None
    handle: str
    ig_link: Optional[str] = None
    gender: Optional[str] = None
    language: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    verified: bool = False
    has_email: bool = False
    has_phone: bool = False
    primary_category: Optional[str] = None
    all_categories: Optional[List[str]] = None
    followers: Optional[int] = None
    er: Optional[float] = None
    avg_likes: Optional[float] = None
    avg_comments: Optional[float] = None
    avg_views: Optional[float] = None
    view_rate: Optional[float] = None
    content_count: Optional[int] = None
    ranking: Optional[int] = None
    tier: Optional[str] = None
    email: Optional[str] = None
    bio_text: Optional[str] = None
    is_private: bool = False
    enrichment_status: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class InfluencerSearchResponse(BaseModel):
    influencers: List[InfluencerResponse]
    total: int
    page: int
    page_size: int
    total_pages: int


class InfluencerStats(BaseModel):
    """Quick stats about the influencer database."""
    total: int
    by_tier: dict  # {"nano": 5000, "micro": 20000, ...}
    by_category: dict  # {"Fashion": 15000, ...}
    by_state: dict  # {"Maharashtra": 19000, ...}
    with_email: int
    with_phone: int
