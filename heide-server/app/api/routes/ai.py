from fastapi import APIRouter, Depends, HTTPException, status, Request
from fastapi.responses import StreamingResponse
from app.core.auth import get_current_user, get_optional_user
from app.core.ai_client import ai_client
from app.services.database_service import DatabaseService
from app.services.usage_service import UsageService
from app.core.auth import get_supabase_service_client, get_supabase_client
from app.models.schemas import APIResponse
import logging
import json
import asyncio

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/ai", tags=["AI"])


def get_db():
    return DatabaseService(get_supabase_service_client())


def get_usage_service():
    return UsageService(get_supabase_client())


@router.post("/chat/completions")
async def chat_completions(
    request: Request,
    current_user: dict = Depends(get_current_user),
    db: DatabaseService = Depends(get_db),
    usage_service: UsageService = Depends(get_usage_service)
):
    """Proxy chat completions to OpenAI-compatible API."""
    body = await request.json()

    model = body.get("model", "gpt-4")
    messages = body.get("messages", [])
    stream = body.get("stream", False)

    estimated_tokens = sum(
        len(msg.get("content", "").split()) * 4 // 3
        for msg in messages
    )

    has_access = await usage_service.check_and_update_usage(
        current_user.id,
        estimated_tokens
    )

    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Daily token limit exceeded. Please upgrade your plan."
        )

    try:
        if model.startswith("gpt-") or model.startswith("o1-"):
            response = await ai_client.call_openai(
                endpoint="/chat/completions",
                json_data=body
            )

            tokens_used = response.get("usage", {}).get(
                "total_tokens", estimated_tokens
            )
            await usage_service.record_usage(
                user_id=current_user.id,
                tokens_used=tokens_used,
                provider="openai",
                model=model
            )

            return response

        elif model.startswith("claude-"):
            anthropic_messages = []
            for msg in messages:
                anthropic_messages.append({
                    "role": msg["role"],
                    "content": msg["content"]
                })

            anthropic_body = {
                "model": model,
                "messages": anthropic_messages,
                "max_tokens": body.get("max_tokens", 4096),
                "temperature": body.get("temperature", 1.0),
                "stream": stream
            }

            if "system" in body:
                anthropic_body["system"] = body["system"]

            response = await ai_client.call_anthropic(
                endpoint="/messages",
                json_data=anthropic_message
            )

            tokens_used = response.get("usage", {}).get(
                "input_tokens", 0
            ) + response.get("usage", {}).get(
                "output_tokens", 0
            )

            return {
                "id": response.get("id"),
                "type": "message",
                "role": "assistant",
                "content": response.get("content", []),
                "model": model,
                "usage": {
                    "input_tokens": response.get("usage", {}).get("input_tokens"),
                    "output_tokens": response.get("usage", {}).get("output_tokens")
                }
            }

        elif model.startswith("deepseek-"):
            response = await ai_client.call_deepseek(
                endpoint="/chat/completions",
                json_data=body
            )

            tokens_used = response.get("usage", {}).get(
                "total_tokens", estimated_tokens
            )
            await usage_service.record_usage(
                user_id=current_user.id,
                tokens_used=tokens_used,
                provider="deepseek",
                model=model
            )

            return response

        else:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported model: {model}"
            )

    except Exception as e:
        logger.error(f"AI API error: {e}")
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"AI service error: {str(e)}"
        )


@router.post("/chat/completions/stream")
async def chat_completions_stream(
    request: Request,
    current_user: dict = Depends(get_current_user),
    db: DatabaseService = Depends(get_db),
    usage_service: UsageService = Depends(get_usage_service)
):
    """Streaming chat completions proxy."""
    body = await request.json()

    model = body.get("model", "gpt-4")
    messages = body.get("messages", [])

    estimated_tokens = sum(
        len(msg.get("content", "").split()) * 4 // 3
        for msg in messages
    )

    has_access = await usage_service.check_and_update_usage(
        current_user.id,
        estimated_tokens
    )

    if not has_access:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Daily token limit exceeded. Please upgrade your plan."
        )

    async def event_generator():
        try:
            if model.startswith("gpt-") or model.startswith("o1-"):
                async with ai_client._get_client("openai") as client:
                    async with client.stream(
                        "POST",
                        "/chat/completions",
                        json=body
                    ) as response:
                        async for line in response.aiter_lines():
                            if line.startswith("data: "):
                                yield line + "\n\n"

                                data = line[6:]
                                if data != "[DONE]":
                                    try:
                                        parsed = json.loads(data)
                                        usage = parsed.get("usage", {})
                                        if usage:
                                            tokens = usage.get(
                                                "total_tokens", 0
                                            )
                                            if tokens > 0:
                                                await usage_service.record_usage(
                                                    user_id=current_user.id,
                                                    tokens_used=tokens,
                                                    provider="openai",
                                                    model=model
                                                )
                                    except:
                                        pass

        except Exception as e:
            logger.error(f"Stream error: {e}")
            yield f'data: {{"error": "{str(e)}"}}\n\n'

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.get("/models")
async def list_models(
    current_user: dict = Depends(get_current_user)
):
    """List available AI models."""
    models = [
        {"id": "gpt-4o", "name": "GPT-4o", "provider": "openai"},
        {"id": "gpt-4o-mini", "name": "GPT-4o Mini", "provider": "openai"},
        {"id": "gpt-4-turbo", "name": "GPT-4 Turbo", "provider": "openai"},
        {"id": "o1-preview", "name": "O1 Preview", "provider": "openai"},
        {"id": "o1-mini", "name": "O1 Mini", "provider": "openai"},
        {"id": "claude-3-5-sonnet-20241022", "name": "Claude 3.5 Sonnet", "provider": "anthropic"},
        {"id": "claude-3-opus-20240229", "name": "Claude 3 Opus", "provider": "anthropic"},
        {"id": "claude-3-haiku-20240307", "name": "Claude 3 Haiku", "provider": "anthropic"},
        {"id": "deepseek-chat", "name": "DeepSeek Chat", "provider": "deepseek"},
        {"id": "deepseek-coder", "name": "DeepSeek Coder", "provider": "deepseek"},
    ]

    return APIResponse(
        success=True,
        message="Models retrieved",
        data=models
    )
