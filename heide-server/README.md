# HEIDE Server

Python FastAPI server for HEIDE - AI Proxy & Subscription Management

## Features

- **AI API Proxy**: Forward requests to OpenAI, Anthropic, DeepSeek APIs
- **User Management**: Supabase auth integration
- **Subscription Management**: Stripe integration for paid plans
- **Usage Tracking**: Daily token limits based on subscription tier

## Tech Stack

- FastAPI
- Supabase (Auth + Database)
- Stripe (Payments)
- httpx (AI API calls)

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in your values:
   ```bash
   cp .env.example .env
   ```

3. Set up Supabase:
   - Create a new Supabase project
   - Run the SQL in `database/schema.sql` in the Supabase SQL Editor

4. Set up Stripe:
   - Create a Stripe account
   - Create products/pricing for Pro and Enterprise tiers
   - Add the price IDs to your `.env`

5. Run the server:
   ```bash
   chmod +x run.sh
   ./run.sh
   ```

## API Endpoints

### User
- `GET /api/user/profile` - Get user profile
- `PUT /api/user/profile` - Update user profile

### Subscription
- `POST /api/subscription/create-checkout-session` - Create Stripe checkout
- `POST /api/subscription/create-portal-session` - Create customer portal session
- `POST /api/subscription/cancel` - Cancel subscription
- `GET /api/subscription/status` - Get subscription status
- `POST /api/subscription/webhook` - Stripe webhook handler

### AI
- `POST /api/ai/chat/completions` - Chat completions (non-streaming)
- `POST /api/ai/chat/completions/stream` - Chat completions (streaming)
- `GET /api/ai/models` - List available models

### Usage
- `GET /api/usage/current` - Get current usage
- `GET /api/usage/stats` - Get detailed usage stats

## Subscription Tiers

| Tier | Daily Token Limit | Price |
|------|-------------------|-------|
| Free | 100,000 | $0 |
| Pro | 1,000,000 | $X/mo |
| Enterprise | 10,000,000 | $Y/mo |

## Deployment

The server can be deployed to any Python hosting service:
- Render
- Railway
- Fly.io
- AWS ECS
- Docker container

Example Dockerfile:
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```
