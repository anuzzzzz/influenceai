"""Brand models — request/response schemas."""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class BrandCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=200)
    category: Optional[str] = None
    city: Optional[str] = None
    website: Optional[str] = None
    ig_handle: Optional[str] = None


class BrandUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    city: Optional[str] = None
    website: Optional[str] = None
    ig_handle: Optional[str] = None
    outreach_email: Optional[str] = None
    outreach_email_name: Optional[str] = None
    channel_priority: Optional[List[str]] = None


class BrandResponse(BaseModel):
    id: UUID
    user_id: UUID
    name: str
    category: Optional[str] = None
    city: Optional[str] = None
    website: Optional[str] = None
    ig_handle: Optional[str] = None
    ig_status: str = "disconnected"
    manager_ig_status: str = "disconnected"
    outreach_email: Optional[str] = None
    outreach_email_name: Optional[str] = None
    plan: str = "free"
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class InstagramConnectRequest(BaseModel):
    """Brand provides IG credentials to connect."""
    username: str
    password: str
    account_type: str = "brand"  # "brand" or "manager"
