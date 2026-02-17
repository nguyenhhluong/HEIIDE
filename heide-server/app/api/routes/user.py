from fastapi import APIRouter, Depends, HTTPException, status
from app.core.auth import get_current_user
from app.services.database_service import DatabaseService
from app.core.auth import get_supabase_service_client
from app.models.schemas import UserProfile, APIResponse

router = APIRouter(prefix="/user", tags=["User"])


def get_db():
    return DatabaseService(get_supabase_service_client())


@router.get("/profile", response_model=UserProfile)
async def get_user_profile(
    current_user: dict = Depends(get_current_user),
    db: DatabaseService = Depends(get_db)
):
    """Get current user profile."""
    profile = await db.get_user_profile(current_user.id)

    if not profile:
        await db.create_user_profile(
            user_id=current_user.id,
            email=current_user.email,
            name=current_user.user_metadata.get("name")
        )
        profile = await db.get_user_profile(current_user.id)

    return UserProfile(
        id=profile["id"],
        email=profile["email"],
        name=profile.get("name"),
        stripe_customer_id=profile.get("stripe_customer_id"),
        subscription_tier=profile.get("subscription_tier", "free"),
        subscription_status=profile.get("subscription_status", "inactive"),
        tokens_used_today=profile.get("tokens_used_today", 0),
        tokens_limit=profile.get("tokens_limit", 100000),
        created_at=profile["created_at"]
    )


@router.put("/profile")
async def update_user_profile(
    name: str = None,
    current_user: dict = Depends(get_current_user),
    db: DatabaseService = Depends(get_db)
):
    """Update user profile."""
    updates = {}
    if name:
        updates["name"] = name

    if updates:
        await db.update_user_profile(current_user.id, updates)

    return APIResponse(
        success=True,
        message="Profile updated"
    )
