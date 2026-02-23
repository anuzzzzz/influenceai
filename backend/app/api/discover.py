"""
Discovery API — search and browse influencer database.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from app.core import get_current_user, AuthUser
from app.dependencies import get_supabase_client
from app.models.influencer import (
    InfluencerResponse,
    InfluencerSearchResponse,
    InfluencerStats,
)
from typing import Optional
import math

router = APIRouter(prefix="/api", tags=["discover"])


@router.get("/discover", response_model=InfluencerSearchResponse)
async def search_influencers(
    user: AuthUser = Depends(get_current_user),
    query: Optional[str] = Query(None, description="Search by name or handle"),
    category: Optional[str] = Query(None),
    city: Optional[str] = Query(None),
    state: Optional[str] = Query(None),
    gender: Optional[str] = Query(None),
    tier: Optional[str] = Query(None),
    follower_min: Optional[int] = Query(None),
    follower_max: Optional[int] = Query(None),
    er_min: Optional[float] = Query(None),
    has_email: Optional[bool] = Query(None),
    verified: Optional[bool] = Query(None),
    sort_by: str = Query("followers", description="followers|er|avg_views|avg_likes"),
    sort_order: str = Query("desc", description="asc|desc"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
):
    """Search influencers with filters and pagination."""
    supabase = get_supabase_client()

    # Build query with count
    q = supabase.table("influencers").select("*", count="exact")

    # Text search on name/handle
    if query:
        # Use ilike for simple text matching
        q = q.or_(f"name.ilike.%{query}%,handle.ilike.%{query}%")

    # Filters
    if category:
        q = q.eq("primary_category", category)
    if city:
        q = q.eq("city", city)
    if state:
        q = q.eq("state", state)
    if gender and gender != "any":
        q = q.eq("gender", gender)
    if tier:
        q = q.eq("tier", tier)
    if follower_min is not None:
        q = q.gte("followers", follower_min)
    if follower_max is not None:
        q = q.lte("followers", follower_max)
    if er_min is not None:
        q = q.gte("er", er_min)
    if has_email is not None:
        q = q.eq("has_email", has_email)
    if verified is not None:
        q = q.eq("verified", verified)

    # Sorting
    valid_sorts = {"followers", "er", "avg_views", "avg_likes", "avg_comments", "content_count", "created_at"}
    if sort_by not in valid_sorts:
        sort_by = "followers"
    desc = sort_order.lower() != "asc"
    q = q.order(sort_by, desc=desc)

    # Pagination
    offset = (page - 1) * page_size
    q = q.range(offset, offset + page_size - 1)

    result = q.execute()

    total = result.count or 0
    total_pages = max(1, math.ceil(total / page_size))

    return InfluencerSearchResponse(
        influencers=result.data,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


@router.get("/influencers/{influencer_id}", response_model=InfluencerResponse)
async def get_influencer(
    influencer_id: str,
    user: AuthUser = Depends(get_current_user),
):
    """Get single influencer by ID."""
    supabase = get_supabase_client()
    result = supabase.table("influencers").select("*").eq("id", influencer_id).execute()

    if not result.data:
        raise HTTPException(status_code=404, detail="Influencer not found")

    return result.data[0]


@router.get("/discover/stats", response_model=InfluencerStats)
async def get_discover_stats(
    user: AuthUser = Depends(get_current_user),
):
    """Get quick stats about the influencer database."""
    supabase = get_supabase_client()

    # Total count
    total_result = supabase.table("influencers").select("id", count="exact").execute()
    total = total_result.count or 0

    # By tier - use RPC or manual count
    # For now, do individual queries (fast with indexes)
    tiers = {}
    for t in ["nano", "micro", "mid", "macro", "mega"]:
        r = supabase.table("influencers").select("id", count="exact").eq("tier", t).execute()
        tiers[t] = r.count or 0

    # With email/phone
    email_r = supabase.table("influencers").select("id", count="exact").eq("has_email", True).execute()
    phone_r = supabase.table("influencers").select("id", count="exact").eq("has_phone", True).execute()

    return InfluencerStats(
        total=total,
        by_tier=tiers,
        by_category={},  # expensive query, skip for now
        by_state={},  # expensive query, skip for now
        with_email=email_r.count or 0,
        with_phone=phone_r.count or 0,
    )


@router.get("/discover/categories")
async def get_categories(
    user: AuthUser = Depends(get_current_user),
):
    """Get unique categories in the database."""
    supabase = get_supabase_client()
    # Get distinct categories - Supabase doesn't have DISTINCT,
    # so we use a small RPC or just fetch a sample
    result = supabase.rpc("get_distinct_categories").execute()

    if result.data:
        return {"categories": [r["primary_category"] for r in result.data if r.get("primary_category")]}

    # Fallback: hardcoded from Reelax categories
    return {"categories": [
        "Fashion and Lifestyle",
        "Travel",
        "Food and Drinks",
        "Entertainment",
        "Health and Fitness",
        "Sports",
        "Beauty and Makeup",
        "Technology",
        "Education",
        "Art and Photography",
        "Automobile",
        "Business and Finance",
        "News and Politics",
        "Science",
        "Agriculture",
    ]}


@router.get("/discover/cities")
async def get_cities(
    user: AuthUser = Depends(get_current_user),
):
    """Get unique cities in the database."""
    supabase = get_supabase_client()
    result = supabase.rpc("get_distinct_cities").execute()

    if result.data:
        return {"cities": [r["city"] for r in result.data if r.get("city")]}

    # Fallback top cities
    return {"cities": [
        "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
        "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Lucknow",
        "Chandigarh", "Bhopal", "Indore", "Surat", "Kochi",
    ]}


@router.post("/import/handles")
async def import_handles(
    data: dict,
    user: AuthUser = Depends(get_current_user),
):
    """
    BYO mode: paste handles, we find them in DB or create stubs.
    Body: { "handles": ["creator1", "creator2"], "campaign_id": "..." }
    """
    handles = data.get("handles", [])
    campaign_id = data.get("campaign_id")

    if not handles:
        raise HTTPException(status_code=400, detail="No handles provided")

    supabase = get_supabase_client()

    # Clean handles
    clean = [h.strip().lower().lstrip("@") for h in handles if h.strip()]

    # Find existing
    found = []
    not_found = []

    # Query in batches of 50
    for i in range(0, len(clean), 50):
        batch = clean[i:i + 50]
        result = supabase.table("influencers") \
            .select("id, handle") \
            .in_("handle", batch) \
            .execute()

        found_handles = {r["handle"] for r in result.data}
        found.extend(result.data)
        not_found.extend([h for h in batch if h not in found_handles])

    # Create stubs for not found (will be enriched later)
    created = []
    if not_found:
        stubs = [{
            "handle": h,
            "ig_link": f"https://instagram.com/{h}",
            "source": "byo_import",
            "enrichment_status": "pending",
        } for h in not_found]

        result = supabase.table("influencers").upsert(
            stubs, on_conflict="handle"
        ).execute()
        created = result.data or []

    # If campaign_id provided, add all to campaign_influencers
    if campaign_id:
        all_ids = [r["id"] for r in found] + [r["id"] for r in created]
        if all_ids:
            rows = [{"campaign_id": campaign_id, "influencer_id": iid} for iid in all_ids]
            supabase.table("campaign_influencers").upsert(
                rows, on_conflict="campaign_id,influencer_id"
            ).execute()

    return {
        "found": len(found),
        "created": len(created),
        "total": len(found) + len(created),
        "not_found_handles": not_found[:20],  # show first 20
    }


@router.get("/discover/states")
async def get_states(
    user: AuthUser = Depends(get_current_user),
):
    """Get unique states in the database."""
    supabase = get_supabase_client()
    result = supabase.rpc("get_distinct_states").execute()

    if result.data:
        return {"states": [r["state"] for r in result.data if r.get("state")]}

    return {"states": [
        "Maharashtra", "Delhi", "Karnataka", "Tamil Nadu", "Uttar Pradesh",
        "Gujarat", "West Bengal", "Telangana", "Rajasthan", "Kerala",
    ]}
