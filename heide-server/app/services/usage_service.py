import logging
from datetime import datetime, timezone, timedelta
from typing import Optional
from supabase import Client
from app.core.config import settings

logger = logging.getLogger(__name__)


class UsageService:
    """Service for tracking and managing usage."""

    def __init__(self, supabase: Client):
        self.supabase = supabase

    async def get_today_usage(self, user_id: str) -> int:
        """Get token usage for today."""
        today_start = datetime.now(timezone.utc).replace(
            hour=0, minute=0, second=0, microsecond=0
        )

        response = self.supabase.table("usage_records").select(
            "tokens_used"
        ).eq(
            "user_id", user_id
        ).gte(
            "timestamp", today_start.isoformat()
        ).execute()

        total = sum(record.get("tokens_used", 0) for record in response.data)
        return total

    async def get_user_limit(self, user_id: str) -> int:
        """Get user's daily token limit based on subscription."""
        response = self.supabase.table("user_profiles").select(
            "subscription_tier"
        ).eq("id", user_id).execute()

        if not response.data:
            return settings.FREE_TOKENS_PER_DAY

        tier = response.data[0].get("subscription_tier", "free")

        if tier == "pro":
            return settings.PRO_TOKENS_PER_DAY
        elif tier == "enterprise":
            return settings.PRO_TOKENS_PER_DAY * 10

        return settings.FREE_TOKENS_PER_DAY

    async def check_and_update_usage(
        self,
        user_id: str,
        tokens_to_use: int
    ) -> bool:
        """Check if user has enough tokens and update usage."""
        current_usage = await self.get_today_usage(user_id)
        limit = await self.get_user_limit(user_id)

        if current_usage + tokens_to_use > limit:
            return False

        return True

    async def record_usage(
        self,
        user_id: str,
        tokens_used: int,
        provider: str,
        model: str,
        cost: Optional[float] = None
    ):
        """Record usage to database."""
        try:
            self.supabase.table("usage_records").insert({
                "user_id": user_id,
                "tokens_used": tokens_used,
                "provider": provider,
                "model": model,
                "cost_usd": cost,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }).execute()
        except Exception as e:
            logger.error(f"Error recording usage: {e}")

    async def get_usage_stats(
        self,
        user_id: str,
        days: int = 30
    ) -> dict:
        """Get usage statistics for a user."""
        start_date = datetime.now(timezone.utc) - timedelta(days=days)

        response = self.supabase.table("usage_records").select(
            "tokens_used, provider, model, timestamp"
        ).eq("user_id", user_id).gte(
            "timestamp", start_date.isoformat()
        ).execute()

        stats = {
            "total_tokens": 0,
            "by_provider": {},
            "by_model": {},
            "daily": {}
        }

        for record in response.data:
            tokens = record.get("tokens_used", 0)
            stats["total_tokens"] += tokens

            provider = record.get("provider", "unknown")
            stats["by_provider"][provider] = stats["by_provider"].get(
                provider, 0
            ) + tokens

            model = record.get("model", "unknown")
            stats["by_model"][model] = stats["by_model"].get(model, 0) + tokens

            date = record.get("timestamp", "")[:10]
            stats["daily"][date] = stats["daily"].get(date, 0) + tokens

        return stats
