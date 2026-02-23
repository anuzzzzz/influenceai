"""
AI Matching Service — scores and ranks influencers for a campaign.

Uses a two-step approach:
1. SQL pre-filter: narrow 120K → ~500 candidates using hard filters
2. Claude scoring: rank candidates by fit (category, ER, audience, content style)
"""
import os
import json
import math
from typing import Optional
from supabase import Client


def pre_filter_candidates(
    supabase: Client,
    niche: Optional[str] = None,
    target_city: Optional[str] = None,
    target_state: Optional[str] = None,
    target_gender: Optional[str] = None,
    follower_min: int = 5000,
    follower_max: int = 200000,
    er_min: float = 0.5,
    has_email: Optional[bool] = None,
    limit: int = 500,
) -> list:
    """
    Step 1: SQL pre-filter to get candidates matching hard criteria.
    Returns up to `limit` influencers sorted by ER descending.
    """
    q = supabase.table("influencers").select(
        "id, name, handle, ig_link, gender, city, state, "
        "primary_category, all_categories, followers, er, "
        "avg_likes, avg_comments, avg_views, view_rate, "
        "content_count, tier, has_email, has_phone, verified"
    )

    # Hard filters
    q = q.gte("followers", follower_min)
    q = q.lte("followers", follower_max)

    if er_min:
        q = q.gte("er", er_min)

    if niche:
        q = q.eq("primary_category", niche)

    if target_city and target_city != "Pan-India":
        q = q.eq("city", target_city)

    if target_state:
        q = q.eq("state", target_state)

    if target_gender and target_gender != "any":
        q = q.eq("gender", target_gender)

    if has_email:
        q = q.eq("has_email", True)

    # Sort by ER descending, limit
    q = q.order("er", desc=True).limit(limit)

    result = q.execute()
    return result.data or []


def score_influencer(influencer: dict, campaign: dict) -> dict:
    """
    Step 2: Score an individual influencer for campaign fit.
    Returns the influencer dict with added `match_score` and `match_reasons`.

    Scoring (0-100):
    - Category match: 30 pts
    - Engagement rate: 25 pts
    - Follower sweet spot: 20 pts
    - Location match: 15 pts
    - Contactability: 10 pts
    """
    score = 0
    reasons = []

    # --- Category match (30 pts) ---
    campaign_niche = (campaign.get("niche") or "").lower()
    primary_cat = (influencer.get("primary_category") or "").lower()
    all_cats = [c.lower() for c in (influencer.get("all_categories") or [])]

    if campaign_niche:
        if campaign_niche in primary_cat or primary_cat in campaign_niche:
            score += 30
            reasons.append("Primary category match")
        elif any(campaign_niche in c or c in campaign_niche for c in all_cats):
            score += 20
            reasons.append("Secondary category match")
        else:
            score += 5  # at least passed pre-filter
    else:
        score += 15  # no niche preference = neutral

    # --- Engagement rate (25 pts) ---
    er = influencer.get("er") or 0
    if er >= 5:
        score += 25
        reasons.append(f"Excellent ER ({er}%)")
    elif er >= 3:
        score += 20
        reasons.append(f"Good ER ({er}%)")
    elif er >= 1.5:
        score += 12
        reasons.append(f"Average ER ({er}%)")
    elif er >= 0.5:
        score += 5

    # --- Follower sweet spot (20 pts) ---
    followers = influencer.get("followers") or 0
    target_min = campaign.get("follower_min") or 5000
    target_max = campaign.get("follower_max") or 200000
    midpoint = (target_min + target_max) / 2

    if target_min <= followers <= target_max:
        # How close to midpoint (sweet spot)?
        distance = abs(followers - midpoint) / max(midpoint, 1)
        pts = max(10, int(20 * (1 - distance)))
        score += pts
        if followers >= midpoint * 0.8 and followers <= midpoint * 1.2:
            reasons.append("Ideal follower range")
    else:
        score += 5  # still passed pre-filter somehow

    # --- Location match (15 pts) ---
    target_city = (campaign.get("target_city") or "").lower()
    inf_city = (influencer.get("city") or "").lower()
    inf_state = (influencer.get("state") or "").lower()

    if not target_city or target_city == "pan-india":
        score += 10  # no location pref
    elif target_city == inf_city:
        score += 15
        reasons.append(f"City match ({influencer.get('city')})")
    elif inf_state and target_city in inf_state:
        score += 8
        reasons.append(f"State match ({influencer.get('state')})")

    # --- Contactability (10 pts) ---
    if influencer.get("has_email"):
        score += 5
        reasons.append("Email available")
    if influencer.get("has_phone"):
        score += 3
    if influencer.get("verified"):
        score += 2
        reasons.append("Verified account")

    influencer["match_score"] = min(score, 100)
    influencer["match_reasons"] = reasons
    return influencer


def match_influencers(supabase: Client, campaign: dict, limit: int = 100) -> list:
    """
    Full matching pipeline: pre-filter → score → rank → return top N.
    """
    # Step 1: Get candidates
    candidates = pre_filter_candidates(
        supabase,
        niche=campaign.get("niche"),
        target_city=campaign.get("target_city"),
        target_gender=campaign.get("target_gender"),
        follower_min=campaign.get("follower_min", 5000),
        follower_max=campaign.get("follower_max", 200000),
        er_min=campaign.get("er_min", 0.5),
        limit=500,  # pre-filter pool
    )

    if not candidates:
        return []

    # Step 2: Score each candidate
    scored = [score_influencer(c, campaign) for c in candidates]

    # Step 3: Sort by match_score descending
    scored.sort(key=lambda x: x.get("match_score", 0), reverse=True)

    # Return top N
    return scored[:limit]
