# InfluenceAI — AI Influencer Marketing Platform

> "Google AdWords for Influencers" for Indian D2C brands

## Tech Stack

- **Frontend**: Next.js 14 + Tailwind CSS + Zustand + Supabase Realtime
- **Backend**: FastAPI (Python 3.11+) + Supabase (Postgres + Auth)
- **AI**: Claude API (Sonnet 4) with structured JSON output
- **Queue**: Upstash Redis (BullMQ-style job queue)
- **Email**: Resend
- **Instagram**: instagrapi
- **Deploy**: Vercel (frontend) + Railway (backend + workers)

## Project Structure

```
influenceai/
├── backend/                    # FastAPI + Workers
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py            # FastAPI app entry
│   │   ├── config.py          # Settings from env vars
│   │   ├── dependencies.py    # Shared deps (db, redis, etc.)
│   │   ├── api/               # API route modules
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── campaigns.py
│   │   │   ├── conversations.py
│   │   │   ├── discover.py
│   │   │   ├── imports.py
│   │   │   └── admin.py
│   │   ├── services/          # Business logic
│   │   │   ├── __init__.py
│   │   │   ├── campaign_service.py
│   │   │   ├── conversation_service.py
│   │   │   ├── enrichment_service.py
│   │   │   ├── instagram_service.py
│   │   │   ├── email_service.py
│   │   │   ├── agent_service.py
│   │   │   └── budget_service.py
│   │   ├── models/            # Pydantic models
│   │   │   ├── __init__.py
│   │   │   ├── brand.py
│   │   │   ├── campaign.py
│   │   │   ├── influencer.py
│   │   │   ├── conversation.py
│   │   │   └── message.py
│   │   ├── workers/           # Background workers
│   │   │   ├── __init__.py
│   │   │   ├── dm_sender.py
│   │   │   ├── inbox_poller.py
│   │   │   ├── followup_scheduler.py
│   │   │   ├── follow_checker.py
│   │   │   └── enrichment_worker.py
│   │   └── core/              # Shared utilities
│   │       ├── __init__.py
│   │       ├── state_machine.py
│   │       ├── circuit_breaker.py
│   │       ├── encryption.py
│   │       └── audit.py
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py
│   │   ├── test_auth.py
│   │   ├── test_campaigns.py
│   │   ├── test_state_machine.py
│   │   ├── test_budget.py
│   │   └── test_agent.py
│   ├── supabase/
│   │   └── schema.sql         # Full database schema
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── .env.example
│   ├── Dockerfile
│   └── pyproject.toml
│
├── frontend/                   # Next.js 14
│   ├── src/
│   │   ├── app/               # App Router pages
│   │   ├── components/        # React components
│   │   ├── lib/               # Supabase client, utils
│   │   ├── stores/            # Zustand stores
│   │   └── types/             # TypeScript types
│   ├── package.json
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   └── .env.local.example
│
├── scripts/                    # Data import, admin tools
│   ├── import_reelax.py
│   ├── import_qoruz.py
│   └── seed_test_data.py
│
└── docker-compose.yml          # Local dev (Postgres + Redis)
```

## Local Development Setup (M2 MacBook)

### Prerequisites
```bash
# Python 3.11+
brew install python@3.11

# Node.js 20+
brew install node

# Docker (for local Postgres + Redis, optional if using Supabase cloud)
brew install --cask docker
```

### Backend Setup
```bash
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pip install -r requirements-dev.txt
cp .env.example .env
# Edit .env with your Supabase + API keys

# Run tests
pytest tests/ -v

# Start server
uvicorn app.main:app --reload --port 8000
```

### Frontend Setup
```bash
cd frontend
npm install
cp .env.local.example .env.local
# Edit .env.local with your Supabase keys

# Start dev server
npm run dev
```

### Database Setup
1. Create a Supabase project at https://supabase.com
2. Go to SQL Editor
3. Paste and run `backend/supabase/schema.sql`
4. Copy your project URL and anon key to `.env` files

## Phase Build Order

- **Phase 1**: Project setup + DB schema + Auth ✅
- **Phase 2**: Influencer database + Discovery API
- **Phase 3**: Campaign creator (Mode A + Mode B)
- **Phase 4**: AI Agent + Instagram outreach
- **Phase 5**: Dashboard + Conversations UI
- **Phase 6**: Hardening + Multi-channel + Ship
