from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


# User models
class UserCreate(BaseModel):
    email: str
    password: str
    name: Optional[str] = None


class UserResponse(BaseModel):
    id: str
    email: str
    name: Optional[str] = None
    created_at: datetime


class UserProfile(BaseModel):
    id: str
    email: str
    name: Optional[str] = None
    stripe_customer_id: Optional[str] = None
    subscription_tier: str = "free"
    subscription_status: str = "inactive"
    tokens_used_today: int = 0
    tokens_limit: int = 100000
    created_at: datetime


# Subscription models
class SubscriptionCreate(BaseModel):
    price_id: str
    success_url: str
    cancel_url: str


class SubscriptionResponse(BaseModel):
    id: str
    status: str
    current_period_start: Optional[datetime]
    current_period_end: Optional[datetime]


class CheckoutSessionResponse(BaseModel):
    url: str
    session_id: str


# Usage models
class UsageRecord(BaseModel):
    id: str
    user_id: str
    tokens_used: int
    provider: str
    model: str
    timestamp: datetime


class UsageResponse(BaseModel):
    tokens_used_today: int
    tokens_limit: int
    subscription_tier: str


# AI API models
class ChatMessage(BaseModel):
    role: str
    content: str


class ChatCompletionRequest(BaseModel):
    model: str
    messages: List[ChatMessage]
    temperature: Optional[float] = 1.0
    max_tokens: Optional[int] = 4096
    stream: Optional[bool] = False


class ChatCompletionResponse(BaseModel):
    id: str
    object: str = "chat.completion"
    created: int
    model: str
    choices: List[Dict[str, Any]]
    usage: Optional[Dict[str, int]] = None


# Stripe webhook
class StripeWebhook(BaseModel):
    type: str
    data: Dict[str, Any]


# API Response
class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
