"""Campaign models — request/response schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class CampaignCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    discovery_mode: str = "ai"  # "ai" or "byo"
    campaign_type: Optional[str] = None
    content_type: Optional[str] = None
    niche: Optional[str] = None
    target_city: Optional[str] = None
    target_gender: Optional[str] = "any"
    follower_min: int = 5000
    follower_max: int = 200000
    er_min: float = 1.0
    budget_per_influencer_min: Optional[int] = None
    budget_per_influencer_max: Optional[int] = None
    budget_total: Optional[int] = None
    offer_type: Optional[str] = None
    offer_details: Optional[str] = None
    special_instructions: Optional[str] = None
    brand_voice: Optional[str] = "casual and friendly"
    escalation_threshold: int = 3
    outreach_channel: str = "multi_channel"


class CampaignUpdate(BaseModel):
    name: Optional[str] = None
    status: Optional[str] = None
    budget_total: Optional[int] = None
    special_instructions: Optional[str] = None
    brand_voice: Optional[str] = None


class CampaignResponse(BaseModel):
    id: UUID
    brand_id: UUID
    name: str
    discovery_mode: str
    campaign_type: Optional[str] = None
    content_type: Optional[str] = None
    niche: Optional[str] = None
    target_city: Optional[str] = None
    target_gender: Optional[str] = None
    follower_min: int
    follower_max: int
    status: str
    budget_total: Optional[int] = None
    reserved_budget: int = 0
    committed_budget: int = 0
    offer_type: Optional[str] = None
    offer_details: Optional[str] = None
    total_influencers: int = 0
    total_sent: int = 0
    total_replied: int = 0
    total_confirmed: int = 0
    total_rejected: int = 0
    total_ghosted: int = 0
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class CampaignStats(BaseModel):
    total_influencers: int = 0
    total_sent: int = 0
    total_replied: int = 0
    total_confirmed: int = 0
    total_rejected: int = 0
    total_ghosted: int = 0
    response_rate: float = 0.0
    confirmation_rate: float = 0.0
    budget_total: Optional[int] = None
    reserved_budget: int = 0
    committed_budget: int = 0
    available_budget: Optional[int] = None
