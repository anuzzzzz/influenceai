"""
Auth middleware — verifies Supabase JWT from Authorization header.
Extracts user_id for all protected endpoints.
"""
from fastapi import Request, HTTPException, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from supabase import Client
from app.dependencies import get_supabase_client
from typing import Optional
import httpx

security = HTTPBearer()


class AuthUser:
    """Represents the authenticated user from Supabase JWT."""
    def __init__(self, user_id: str, email: Optional[str] = None):
        self.user_id = user_id
        self.email = email


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
) -> AuthUser:
    """
    Verify Supabase JWT token and return the authenticated user.
    
    The token comes from the frontend's Supabase auth session.
    We verify it by calling Supabase's auth.getUser() with the token.
    """
    token = credentials.credentials
    
    try:
        supabase = get_supabase_client()
        # Verify the JWT by getting the user it belongs to
        user_response = supabase.auth.get_user(token)
        
        if not user_response or not user_response.user:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        user = user_response.user
        return AuthUser(user_id=str(user.id), email=user.email)
        
    except Exception as e:
        if isinstance(e, HTTPException):
            raise
        raise HTTPException(status_code=401, detail=f"Authentication failed: {str(e)}")


async def get_brand_id(
    user: AuthUser = Depends(get_current_user),
) -> str:
    """
    Get the brand ID for the current user.
    Most endpoints need this since everything is brand-scoped.
    """
    supabase = get_supabase_client()
    result = supabase.table("brands").select("id").eq("user_id", user.user_id).execute()
    
    if not result.data:
        raise HTTPException(status_code=404, detail="Brand profile not found. Complete onboarding first.")
    
    return result.data[0]["id"]
