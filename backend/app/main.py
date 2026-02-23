"""
InfluenceAI — FastAPI Backend
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.api import auth, campaigns, discover, admin

settings = get_settings()

app = FastAPI(
    title="InfluenceAI API",
    description="AI Influencer Marketing Platform for Indian D2C Brands",
    version="0.1.0",
    docs_url="/docs" if settings.debug else None,
    redoc_url="/redoc" if settings.debug else None,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.frontend_url,
        "http://localhost:3000",      # local dev
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(auth.router)
app.include_router(campaigns.router)
app.include_router(discover.router)
app.include_router(admin.router)


@app.get("/")
def root():
    return {
        "app": "InfluenceAI API",
        "version": "0.1.0",
        "status": "running",
    }


@app.get("/health")
def health():
    return {"status": "ok"}
