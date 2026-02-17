from fastapi import APIRouter
from app.api.routes import subscriptions, ai, usage, user

api_router = APIRouter()

api_router.include_router(subscriptions.router)
api_router.include_router(ai.router)
api_router.include_router(usage.router)
api_router.include_router(user.router)
