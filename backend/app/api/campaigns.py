"""
Campaign API routes — CRUD, launch, pause, matching.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from app.core import get_current_user, get_brand_id, AuthUser
from app.dependencies import get_supabase_client
from app.models.campaign import CampaignCreate, CampaignUpdate, CampaignResponse
from app.services.ai_matcher import match_influencers
from typing import Optional
import math

router = APIRouter(prefix="/api/campaigns", tags=["campaigns"])


@router.post("", response_model=CampaignResponse)
async def create_campaign(
    data: CampaignCreate,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
):
    """Create a new campaign."""
    supabase = get_supabase_client()

    row = data.model_dump(exclude_none=True)
    row["brand_id"] = brand_id

    result = supabase.table("campaigns").insert(row).execute()

    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create campaign")

    return result.data[0]


@router.get("")
async def list_campaigns(
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
    status: Optional[str] = Query(None),
):
    """List campaigns for the current brand."""
    supabase = get_supabase_client()

    q = supabase.table("campaigns").select("*").eq("brand_id", brand_id)

    if status:
        q = q.eq("status", status)

    q = q.order("created_at", desc=True)
    result = q.execute()

    return result.data or []


@router.get("/{campaign_id}", response_model=CampaignResponse)
async def get_campaign(
    campaign_id: str,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
):
    """Get campaign by ID."""
    supabase = get_supabase_client()
    result = supabase.table("campaigns") \
        .select("*") \
        .eq("id", campaign_id) \
        .eq("brand_id", brand_id) \
        .execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="Campaign not found")

    return result.data[0]


@router.put("/{campaign_id}", response_model=CampaignResponse)
async def update_campaign(
    campaign_id: str,
    data: CampaignUpdate,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
):
    """Update campaign (draft only for full edit, active for status/budget)."""
    supabase = get_supabase_client()

    # Verify ownership
    existing = supabase.table("campaigns") \
        .select("status") \
        .eq("id", campaign_id) \
        .eq("brand_id", brand_id) \
        .execute()

    if not existing.data:
        raise HTTPException(status_code=404, detail="Campaign not found")

    update_data = data.model_dump(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    result = supabase.table("campaigns") \
        .update(update_data) \
        .eq("id", campaign_id) \
        .execute()

    return result.data[0]


# ---- Matching ----

@router.post("/{campaign_id}/match")
async def run_matching(
    campaign_id: str,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
    limit: int = Query(50, ge=10, le=200),
):
    """
    Run AI matching for a campaign.
    Returns scored + ranked influencers without saving yet.
    Brand reviews and approves before we save to campaign_influencers.
    """
    supabase = get_supabase_client()

    # Get campaign
    campaign_result = supabase.table("campaigns") \
        .select("*") \
        .eq("id", campaign_id) \
        .eq("brand_id", brand_id) \
        .execute()

    if not campaign_result.data:
        raise HTTPException(status_code=404, detail="Campaign not found")

    campaign = campaign_result.data[0]

    # Run matching
    matches = match_influencers(supabase, campaign, limit=limit)

    return {
        "campaign_id": campaign_id,
        "total_candidates": len(matches),
        "influencers": matches,
    }


@router.post("/{campaign_id}/shortlist")
async def save_shortlist(
    campaign_id: str,
    data: dict,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
):
    """
    Save approved influencers to campaign shortlist.
    Body: { "influencer_ids": ["uuid1", "uuid2", ...] }
    """
    supabase = get_supabase_client()
    influencer_ids = data.get("influencer_ids", [])

    if not influencer_ids:
        raise HTTPException(status_code=400, detail="No influencers selected")

    # Verify campaign ownership
    campaign_result = supabase.table("campaigns") \
        .select("id, status") \
        .eq("id", campaign_id) \
        .eq("brand_id", brand_id) \
        .execute()

    if not campaign_result.data:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # Insert into campaign_influencers
    rows = [
        {"campaign_id": campaign_id, "influencer_id": iid, "status": "pending"}
        for iid in influencer_ids
    ]

    result = supabase.table("campaign_influencers").upsert(
        rows, on_conflict="campaign_id,influencer_id"
    ).execute()

    # Update campaign influencer count
    supabase.table("campaigns").update({
        "total_influencers": len(influencer_ids)
    }).eq("id", campaign_id).execute()

    return {
        "saved": len(result.data) if result.data else 0,
        "campaign_id": campaign_id,
    }


@router.get("/{campaign_id}/shortlist")
async def get_shortlist(
    campaign_id: str,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
):
    """Get the saved shortlist for a campaign with influencer details."""
    supabase = get_supabase_client()

    # Verify ownership
    campaign_result = supabase.table("campaigns") \
        .select("id") \
        .eq("id", campaign_id) \
        .eq("brand_id", brand_id) \
        .execute()

    if not campaign_result.data:
        raise HTTPException(status_code=404, detail="Campaign not found")

    # Get shortlisted influencer IDs
    shortlist = supabase.table("campaign_influencers") \
        .select("influencer_id, status") \
        .eq("campaign_id", campaign_id) \
        .execute()

    if not shortlist.data:
        return {"influencers": [], "total": 0}

    # Fetch full influencer details
    ids = [s["influencer_id"] for s in shortlist.data]

    # Batch fetch (Supabase in_ filter)
    influencers = []
    for i in range(0, len(ids), 50):
        batch = ids[i:i + 50]
        result = supabase.table("influencers") \
            .select("*") \
            .in_("id", batch) \
            .execute()
        influencers.extend(result.data or [])

    # Merge status from shortlist
    status_map = {s["influencer_id"]: s["status"] for s in shortlist.data}
    for inf in influencers:
        inf["shortlist_status"] = status_map.get(inf["id"], "pending")

    return {"influencers": influencers, "total": len(influencers)}


@router.delete("/{campaign_id}/shortlist/{influencer_id}")
async def remove_from_shortlist(
    campaign_id: str,
    influencer_id: str,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
):
    """Remove an influencer from the campaign shortlist."""
    supabase = get_supabase_client()

    # Verify ownership
    campaign_result = supabase.table("campaigns") \
        .select("id") \
        .eq("id", campaign_id) \
        .eq("brand_id", brand_id) \
        .execute()

    if not campaign_result.data:
        raise HTTPException(status_code=404, detail="Campaign not found")

    supabase.table("campaign_influencers") \
        .delete() \
        .eq("campaign_id", campaign_id) \
        .eq("influencer_id", influencer_id) \
        .execute()

    return {"removed": True}


# ---- Launch / Pause ----

@router.post("/{campaign_id}/launch")
async def launch_campaign(
    campaign_id: str,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
):
    """
    Launch campaign — creates conversations for all shortlisted influencers.
    """
    supabase = get_supabase_client()

    # Get campaign
    campaign_result = supabase.table("campaigns") \
        .select("*") \
        .eq("id", campaign_id) \
        .eq("brand_id", brand_id) \
        .execute()

    if not campaign_result.data:
        raise HTTPException(status_code=404, detail="Campaign not found")

    campaign = campaign_result.data[0]

    if campaign["status"] not in ("draft", "paused"):
        raise HTTPException(status_code=400, detail=f"Cannot launch from status: {campaign['status']}")

    # Get shortlist
    shortlist = supabase.table("campaign_influencers") \
        .select("influencer_id") \
        .eq("campaign_id", campaign_id) \
        .execute()

    if not shortlist.data:
        raise HTTPException(status_code=400, detail="No influencers in shortlist. Run matching first.")

    # Create conversations for each influencer (if not already exists)
    conversations_created = 0
    for item in shortlist.data:
        # Check if conversation already exists
        existing = supabase.table("conversations") \
            .select("id") \
            .eq("campaign_id", campaign_id) \
            .eq("influencer_id", item["influencer_id"]) \
            .execute()

        if not existing.data:
            supabase.table("conversations").insert({
                "campaign_id": campaign_id,
                "influencer_id": item["influencer_id"],
                "brand_id": brand_id,
                "status": "queued",
                "outreach_channel": campaign.get("outreach_channel", "manager_dm"),
                "current_offer": campaign.get("budget_per_influencer_min"),
                "version": 0,
                "negotiation_round": 0,
                "follow_up_count": 0,
            }).execute()
            conversations_created += 1

    # Update campaign status
    supabase.table("campaigns").update({
        "status": "active"
    }).eq("id", campaign_id).execute()

    return {
        "status": "active",
        "conversations_created": conversations_created,
        "total_shortlisted": len(shortlist.data),
    }


@router.post("/{campaign_id}/pause")
async def pause_campaign(
    campaign_id: str,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
):
    """Pause an active campaign."""
    supabase = get_supabase_client()

    result = supabase.table("campaigns") \
        .select("status") \
        .eq("id", campaign_id) \
        .eq("brand_id", brand_id) \
        .execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="Campaign not found")

    if result.data[0]["status"] != "active":
        raise HTTPException(status_code=400, detail="Can only pause active campaigns")

    supabase.table("campaigns").update({
        "status": "paused"
    }).eq("id", campaign_id).execute()

    return {"status": "paused"}


@router.get("/{campaign_id}/stats")
async def get_campaign_stats(
    campaign_id: str,
    user: AuthUser = Depends(get_current_user),
    brand_id: str = Depends(get_brand_id),
):
    """Get campaign stats."""
    supabase = get_supabase_client()

    campaign = supabase.table("campaigns") \
        .select("*") \
        .eq("id", campaign_id) \
        .eq("brand_id", brand_id) \
        .execute()

    if not campaign.data:
        raise HTTPException(status_code=404, detail="Campaign not found")

    c = campaign.data[0]

    # Get conversation status breakdown
    convos = supabase.table("conversations") \
        .select("status") \
        .eq("campaign_id", campaign_id) \
        .execute()

    status_counts = {}
    for conv in (convos.data or []):
        s = conv["status"]
        status_counts[s] = status_counts.get(s, 0) + 1

    budget_total = c.get("budget_total") or 0
    reserved = c.get("reserved_budget") or 0
    committed = c.get("committed_budget") or 0

    return {
        "campaign": c,
        "conversation_breakdown": status_counts,
        "total_conversations": len(convos.data or []),
        "budget": {
            "total": budget_total,
            "reserved": reserved,
            "committed": committed,
            "available": max(0, budget_total - reserved - committed),
            "utilization": round((committed / budget_total * 100), 1) if budget_total else 0,
        },
    }
