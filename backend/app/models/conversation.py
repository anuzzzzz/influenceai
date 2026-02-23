"""Conversation and message models."""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from uuid import UUID


class ConversationResponse(BaseModel):
    id: UUID
    campaign_id: UUID
    influencer_id: str
    brand_id: UUID
    outreach_channel: str = "manager_dm"
    status: str = "queued"
    current_offer: Optional[int] = None
    influencer_ask: Optional[int] = None
    negotiation_round: int = 0
    is_escalated: bool = False
    escalation_reason: Optional[str] = None
    human_took_over: bool = False
    agreed_amount: Optional[int] = None
    agreed_details: Optional[str] = None
    dm_sent_at: Optional[datetime] = None
    first_reply_at: Optional[datetime] = None
    last_message_at: Optional[datetime] = None
    confirmed_at: Optional[datetime] = None
    follow_up_count: int = 0
    created_at: datetime
    updated_at: datetime
    
    # Joined fields (populated when fetching with influencer data)
    influencer_name: Optional[str] = None
    influencer_handle: Optional[str] = None
    influencer_followers: Optional[int] = None
    influencer_profile_pic: Optional[str] = None

    model_config = {"from_attributes": True}


class MessageResponse(BaseModel):
    id: UUID
    conversation_id: UUID
    direction: str
    channel: str = "ig_dm"
    content: str
    status: str = "pending"
    sender_type: Optional[str] = None
    sender_account: Optional[str] = None
    delivered: bool = False
    delivered_at: Optional[datetime] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ManualReplyRequest(BaseModel):
    """Brand manually replies to a conversation."""
    message: str


class ApproveEscalationRequest(BaseModel):
    """Brand approves or rejects an escalated deal."""
    action: str  # "approve" or "reject"
    amount: Optional[int] = None
    message: Optional[str] = None


class ConversationThread(BaseModel):
    """Full conversation with messages."""
    conversation: ConversationResponse
    messages: List[MessageResponse]
