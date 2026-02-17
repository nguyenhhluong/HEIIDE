from fastapi import APIRouter, Depends
from app.core.auth import get_current_user
from app.services.database_service import DatabaseService
from app.services.usage_service import UsageService
from app.core.auth import get_supabase_service_client, get_supabase_client
from app.models.schemas import UsageResponse, APIResponse

router = APIRouter(prefix="/usage", tags=["Usage"])


def get_db():
    return DatabaseService(get_supabase_service_client())


def get_usage_service():
    return UsageService(get_supabase_client())


@router.get("/current", response_model=UsageResponse)
async def get_current_usage(
    current_user: dict = Depends(get_current_user),
    db: DatabaseService = Depends(get_db),
    usage_service: UsageService = Depends(get_usage_service)
):
    """Get current user's usage statistics."""
    profile = await db.get_user_profile(current_user.id)
    tokens_used = await usage_service.get_today_usage(current_user.id)
    tokens_limit = await usage_service.get_user_limit(current_user.id)

    tier = profile.get("subscription_tier", "free") if profile else "free"

    return UsageResponse(
        tokens_used_today=tokens_used,
        tokens_limit=tokens_limit,
        subscription_tier=tier
    )


@router.get("/stats")
async def get_usage_stats(
    days: int = 30,
    current_user: dict = Depends(get_current_user),
    usage_service: UsageService = Depends(get_usage_service)
):
    """Get detailed usage statistics."""
    stats = await usage_service.get_usage_stats(
        user_id=current_user.id,
        days=days
    )

    return APIResponse(
        success=True,
        message="Usage stats retrieved",
        data=stats
    )
