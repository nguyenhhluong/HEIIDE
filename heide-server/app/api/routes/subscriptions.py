from fastapi import APIRouter, Depends, HTTPException, status, Request
from app.core.auth import get_current_user
from app.core.config import settings
from app.models.schemas import (
    SubscriptionCreate,
    CheckoutSessionResponse,
    SubscriptionResponse,
    APIResponse
)
from app.services.stripe_service import stripe_service
from app.services.database_service import DatabaseService
from app.core.auth import get_supabase_service_client

router = APIRouter(prefix="/subscription", tags=["Subscription"])


def get_db():
    return DatabaseService(get_supabase_service_client())


@router.post("/create-checkout-session", response_model=CheckoutSessionResponse)
async def create_checkout_session(
    request: SubscriptionCreate,
    current_user: dict = Depends(get_current_user),
    db: DatabaseService = Depends(get_db)
):
    """Create a Stripe checkout session for subscription."""
    try:
        profile = await db.get_user_profile(current_user.id)
        customer_id = profile.get("stripe_customer_id") if profile else None

        if not customer_id:
            customer_id = stripe_service.get_or_create_customer(
                user_id=current_user.id,
                email=current_user.email,
                name=current_user.user_metadata.get("name")
            )
            await db.update_user_profile(
                current_user.id,
                {"stripe_customer_id": customer_id}
            )

        result = stripe_service.create_checkout_session(
            user_id=current_user.id,
            price_id=request.price_id,
            success_url=request.success_url,
            cancel_url=request.cancel_url,
            customer_email=current_user.email
        )

        return CheckoutSessionResponse(**result)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/create-portal-session")
async def create_portal_session(
    return_url: str,
    current_user: dict = Depends(get_current_user),
    db: DatabaseService = Depends(get_db)
):
    """Create a Stripe customer portal session."""
    profile = await db.get_user_profile(current_user.id)

    if not profile or not profile.get("stripe_customer_id"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active subscription found"
        )

    result = stripe_service.create_portal_session(
        customer_id=profile["stripe_customer_id"],
        return_url=return_url
    )

    return APIResponse(
        success=True,
        message="Portal session created",
        data=result
    )


@router.post("/cancel")
async def cancel_subscription(
    current_user: dict = Depends(get_current_user),
    db: DatabaseService = Depends(get_db)
):
    """Cancel user subscription."""
    profile = await db.get_user_profile(current_user.id)

    if not profile or not profile.get("stripe_subscription_id"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="No active subscription found"
        )

    result = stripe_service.cancel_subscription(
        profile["stripe_subscription_id"]
    )

    await db.update_user_profile(
        current_user.id,
        {
            "subscription_status": "cancelled",
            "subscription_tier": "free"
        }
    )

    return APIResponse(
        success=True,
        message="Subscription cancelled",
        data=result
    )


@router.get("/status", response_model=SubscriptionResponse)
async def get_subscription_status(
    current_user: dict = Depends(get_current_user),
    db: DatabaseService = Depends(get_db)
):
    """Get current subscription status."""
    profile = await db.get_user_profile(current_user.id)

    if not profile or not profile.get("stripe_subscription_id"):
        return SubscriptionResponse(
            id="",
            status="inactive",
            current_period_start=None,
            current_period_end=None
        )

    subscription = stripe_service.get_subscription(
        profile["stripe_subscription_id"]
    )

    return SubscriptionResponse(**subscription)


@router.post("/webhook")
async def stripe_webhook(request: Request):
    """Handle Stripe webhooks."""
    payload = await request.body()
    signature = request.headers.get("stripe-signature")

    if not signature:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Missing stripe-signature header"
        )

    try:
        event = stripe_service.handle_webhook(payload, signature)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    supabase = get_supabase_service_client()
    db = DatabaseService(supabase)

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        user_id = session.get("client_reference_id")
        subscription_id = session.get("subscription")

        if user_id and subscription_id:
            customer_id = session.get("customer")
            subscription = stripe_service.get_subscription(subscription_id)

            tier = "pro"
            if settings.STRIPE_PRICE_ID_ENTERPRISE == subscription.get("price_id"):
                tier = "enterprise"

            await db.update_subscription(
                user_id=user_id,
                stripe_customer_id=customer_id,
                subscription_id=subscription_id,
                tier=tier,
                status="active"
            )

    elif event["type"] == "customer.subscription.updated":
        subscription = event["data"]["object"]
        customer_id = subscription.get("customer")

        user = await db.get_user_by_stripe_customer(customer_id)

        if user:
            status_map = {
                "active": "active",
                "past_due": "past_due",
                "canceled": "cancelled",
                "unpaid": "past_due"
            }

            await db.update_user_profile(
                user["id"],
                {
                    "subscription_status": status_map.get(
                        subscription.get("status"), "inactive"
                    )
                }
            )

    elif event["type"] == "customer.subscription.deleted":
        subscription = event["data"]["object"]
        customer_id = subscription.get("customer")

        user = await db.get_user_by_stripe_customer(customer_id)

        if user:
            await db.update_user_profile(
                user["id"],
                {
                    "subscription_status": "cancelled",
                    "subscription_tier": "free"
                }
            )

    return {"status": "success"}
