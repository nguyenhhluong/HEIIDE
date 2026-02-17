import logging
from supabase import Client
from typing import Optional
from datetime import datetime, timezone

logger = logging.getLogger(__name__)


class DatabaseService:
    """Service for database operations."""

    def __init__(self, supabase: Client):
        self.supabase = supabase

    async def create_user_profile(
        self,
        user_id: str,
        email: str,
        name: Optional[str] = None
    ):
        """Create user profile in database."""
        try:
            self.supabase.table("user_profiles").insert({
                "id": user_id,
                "email": email,
                "name": name,
                "subscription_tier": "free",
                "subscription_status": "inactive",
                "tokens_used_today": 0,
                "tokens_limit": 100000,
                "created_at": datetime.now(timezone.utc).isoformat()
            }).execute()
        except Exception as e:
            logger.error(f"Error creating user profile: {e}")

    async def get_user_profile(self, user_id: str) -> Optional[dict]:
        """Get user profile."""
        response = self.supabase.table("user_profiles").select(
            "*"
        ).eq("id", user_id).execute()

        return response.data[0] if response.data else None

    async def update_user_profile(
        self,
        user_id: str,
        updates: dict
    ):
        """Update user profile."""
        self.supabase.table("user_profiles").update(
            updates
        ).eq("id", user_id).execute()

    async def update_subscription(
        self,
        user_id: str,
        stripe_customer_id: str,
        subscription_id: str,
        tier: str,
        status: str
    ):
        """Update user subscription info."""
        self.supabase.table("user_profiles").update({
            "stripe_customer_id": stripe_customer_id,
            "stripe_subscription_id": subscription_id,
            "subscription_tier": tier,
            "subscription_status": status
        }).eq("id", user_id).execute()

    async def get_user_by_stripe_customer(
        self,
        stripe_customer_id: str
    ) -> Optional[dict]:
        """Get user by Stripe customer ID."""
        response = self.supabase.table("user_profiles").select(
            "*"
        ).eq("stripe_customer_id", stripe_customer_id).execute()

        return response.data[0] if response.data else None
