"""
Admin API routes — kill switch, metrics, system health.
"""
from fastapi import APIRouter, Depends, HTTPException
from app.core import get_current_user, AuthUser
from app.dependencies import get_supabase_client

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.post("/kill-switch")
async def toggle_kill_switch(
    enabled: bool,
    user: AuthUser = Depends(get_current_user),
):
    """Emergency stop all automation."""
    supabase = get_supabase_client()
    
    supabase.table("system_config") \
        .update({"value": enabled}) \
        .eq("key", "automation_enabled") \
        .execute()
    
    # Audit log
    supabase.table("audit_log").insert({
        "actor_type": "user",
        "actor_id": user.user_id,
        "action": "kill_switch_toggle",
        "resource_type": "system",
        "resource_id": "automation_enabled",
        "details": {"enabled": enabled},
    }).execute()
    
    return {"automation_enabled": enabled}


@router.get("/system-status")
async def system_status(
    user: AuthUser = Depends(get_current_user),
):
    """Get system health and config."""
    supabase = get_supabase_client()
    
    # Get all system config
    config = supabase.table("system_config").select("*").execute()
    config_dict = {r["key"]: r["value"] for r in config.data}
    
    # Count active campaigns
    campaigns = supabase.table("campaigns") \
        .select("id", count="exact") \
        .eq("status", "active") \
        .execute()
    
    # Count dead jobs
    dead_jobs = supabase.table("dead_jobs") \
        .select("id", count="exact") \
        .eq("reviewed", False) \
        .execute()
    
    return {
        "automation_enabled": config_dict.get("automation_enabled", True),
        "ig_enabled": config_dict.get("ig_enabled", True),
        "email_enabled": config_dict.get("email_enabled", True),
        "active_campaigns": campaigns.count or 0,
        "unreviewed_dead_jobs": dead_jobs.count or 0,
    }
