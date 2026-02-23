"""
Auth & onboarding API routes.
Supabase handles actual auth — we just manage brand profiles.
"""
from fastapi import APIRouter, Depends, HTTPException
from app.core import get_current_user, AuthUser
from app.dependencies import get_supabase_client
from app.models.brand import BrandCreate, BrandUpdate, BrandResponse

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.get("/me")
async def get_me(user: AuthUser = Depends(get_current_user)):
    """Get current user info + brand profile if exists."""
    supabase = get_supabase_client()
    result = supabase.table("brands") \
        .select("*") \
        .eq("user_id", user.user_id) \
        .execute()
    
    return {
        "user_id": user.user_id,
        "email": user.email,
        "brand": result.data[0] if result.data else None,
        "onboarding_complete": bool(result.data),
    }


@router.post("/onboard", response_model=BrandResponse)
async def onboard_brand(
    data: BrandCreate,
    user: AuthUser = Depends(get_current_user),
):
    """Create brand profile during onboarding."""
    supabase = get_supabase_client()
    
    # Check if brand already exists for this user
    existing = supabase.table("brands") \
        .select("id") \
        .eq("user_id", user.user_id) \
        .execute()
    
    if existing.data:
        raise HTTPException(
            status_code=409,
            detail="Brand profile already exists. Use PUT /api/auth/brand to update."
        )
    
    # Create brand
    result = supabase.table("brands").insert({
        "user_id": user.user_id,
        "name": data.name,
        "category": data.category,
        "city": data.city,
        "website": data.website,
        "ig_handle": data.ig_handle,
    }).execute()
    
    if not result.data:
        raise HTTPException(status_code=500, detail="Failed to create brand profile")
    
    return result.data[0]


@router.put("/brand", response_model=BrandResponse)
async def update_brand(
    data: BrandUpdate,
    user: AuthUser = Depends(get_current_user),
):
    """Update brand profile."""
    supabase = get_supabase_client()
    
    update_data = data.model_dump(exclude_none=True)
    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")
    
    result = supabase.table("brands") \
        .update(update_data) \
        .eq("user_id", user.user_id) \
        .execute()
    
    if not result.data:
        raise HTTPException(status_code=404, detail="Brand profile not found")
    
    return result.data[0]
