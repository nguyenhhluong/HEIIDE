import stripe
import logging
from typing import Optional
from datetime import datetime, timezone
from app.core.config import settings

logger = logging.getLogger(__name__)

stripe.api_key = settings.STRIPE_SECRET_KEY


class StripeService:
    """Service for handling Stripe operations."""

    @staticmethod
    def create_checkout_session(
        user_id: str,
        price_id: str,
        success_url: str,
        cancel_url: str,
        customer_email: Optional[str] = None
    ) -> dict:
        """Create a Stripe checkout session."""
        try:
            session = stripe.checkout.Session.create(
                mode="subscription",
                payment_method_types=["card"],
                line_items=[{
                    "price": price_id,
                    "quantity": 1,
                }],
                success_url=success_url,
                cancel_url=cancel_url,
                client_reference_id=user_id,
                customer_email=customer_email,
                metadata={
                    "user_id": user_id
                }
            )
            return {
                "url": session.url,
                "session_id": session.id
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe checkout error: {e}")
            raise

    @staticmethod
    def create_portal_session(
        customer_id: str,
        return_url: str
    ) -> dict:
        """Create a Stripe customer portal session."""
        try:
            session = stripe.billing_portal.Session.create(
                customer=customer_id,
                return_url=return_url
            )
            return {
                "url": session.url
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe portal error: {e}")
            raise

    @staticmethod
    def cancel_subscription(subscription_id: str) -> dict:
        """Cancel a subscription."""
        try:
            subscription = stripe.Subscription.cancel(subscription_id)
            return {
                "id": subscription.id,
                "status": subscription.status,
                "canceled_at": subscription.canceled_at
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe cancel error: {e}")
            raise

    @staticmethod
    def get_subscription(subscription_id: str) -> dict:
        """Get subscription details."""
        try:
            subscription = stripe.Subscription.retrieve(subscription_id)
            return {
                "id": subscription.id,
                "status": subscription.status,
                "current_period_start": datetime.fromtimestamp(
                    subscription.current_period_start, tz=timezone.utc
                ),
                "current_period_end": datetime.fromtimestamp(
                    subscription.current_period_end, tz=timezone.utc
                ),
                "price_id": subscription.items.data[0].price.id
            }
        except stripe.error.StripeError as e:
            logger.error(f"Stripe get subscription error: {e}")
            raise

    @staticmethod
    def get_or_create_customer(
        user_id: str,
        email: str,
        name: Optional[str] = None
    ) -> str:
        """Get or create a Stripe customer."""
        try:
            customers = stripe.Customer.list(
                limit=1,
                email=email,
                metadata={"user_id": user_id}
            )

            if customers.data:
                return customers.data[0].id

            customer = stripe.Customer.create(
                email=email,
                name=name,
                metadata={"user_id": user_id}
            )
            return customer.id
        except stripe.error.StripeError as e:
            logger.error(f"Stripe customer error: {e}")
            raise

    @staticmethod
    def handle_webhook(payload: bytes, signature: str) -> dict:
        """Handle Stripe webhook."""
        try:
            event = stripe.Webhook.construct_event(
                payload,
                signature,
                settings.STRIPE_WEBHOOK_SECRET
            )
            return event
        except stripe.error.SignatureVerificationError:
            raise ValueError("Invalid signature")


stripe_service = StripeService()
