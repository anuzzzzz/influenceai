"""
Test fixtures for InfluenceAI backend tests.

These tests use mocked Supabase to run without a real database.
For integration tests with real Supabase, set TEST_SUPABASE_URL in env.
"""
import os
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi.testclient import TestClient

# Set dummy env vars BEFORE any app imports
os.environ.setdefault("SUPABASE_URL", "https://test.supabase.co")
os.environ.setdefault("SUPABASE_ANON_KEY", "test-anon-key")
os.environ.setdefault("SUPABASE_SERVICE_KEY", "test-service-key")


# ---- Mock Supabase before importing app ----

class MockSupabaseQuery:
    """Chainable mock for Supabase query builder."""
    
    def __init__(self, data=None, count=None):
        self._data = data or []
        self._count = count
        self._filters = {}
    
    def select(self, *args, **kwargs):
        return self
    
    def insert(self, data):
        import uuid
        from datetime import datetime, timezone
        if isinstance(data, dict):
            if "id" not in data:
                data["id"] = str(uuid.uuid4())
            now = datetime.now(timezone.utc).isoformat()
            data.setdefault("status", "draft")
            data.setdefault("created_at", now)
            data.setdefault("updated_at", now)
            data.setdefault("reserved_budget", 0)
            data.setdefault("committed_budget", 0)
            data.setdefault("total_influencers", 0)
            data.setdefault("total_sent", 0)
            data.setdefault("total_replied", 0)
            data.setdefault("total_confirmed", 0)
            data.setdefault("total_rejected", 0)
            data.setdefault("total_ghosted", 0)
            data.setdefault("ig_status", "disconnected")
            data.setdefault("manager_ig_status", "disconnected")
            data.setdefault("plan", "free")
            data.setdefault("channel_priority", ["manager_dm", "email", "brand_dm"])
            self._data = [data]
        return self
    
    def update(self, data):
        if self._data:
            for item in self._data:
                item.update(data)
        return self
    
    def delete(self):
        return self
    
    def eq(self, col, val):
        self._filters[col] = val
        # Filter data if we have any
        if self._data:
            filtered = [d for d in self._data if d.get(col) == val]
            self._data = filtered if filtered else self._data
        return self
    
    def neq(self, col, val):
        return self
    
    def gte(self, col, val):
        return self
    
    def lte(self, col, val):
        return self
    
    def ilike(self, col, val):
        return self
    
    def or_(self, expr):
        return self
    
    def order(self, col, **kwargs):
        return self
    
    def range(self, start, end):
        return self
    
    def single(self):
        if self._data:
            self._data = [self._data[0]]
        return self
    
    def execute(self):
        result = MagicMock()
        result.data = self._data
        result.count = self._count if self._count is not None else len(self._data)
        return result


class MockSupabaseTable:
    def __init__(self, data=None):
        self._data = data or []
    
    def __call__(self, table_name):
        return MockSupabaseQuery(self._data)


TEST_USER_ID = "11111111-1111-1111-1111-111111111111"
TEST_BRAND_ID = "a1b2c3d4-e5f6-7890-abcd-ef1234567890"


class MockSupabaseAuth:
    def get_user(self, token):
        if token == "valid-token":
            user = MagicMock()
            user.id = TEST_USER_ID
            user.email = "test@example.com"
            result = MagicMock()
            result.user = user
            return result
        raise Exception("Invalid token")


class MockSupabase:
    def __init__(self, table_data=None):
        self._table_data = table_data or {}
        self.auth = MockSupabaseAuth()
    
    def table(self, name):
        data = self._table_data.get(name, [])
        return MockSupabaseQuery(data)


# ---- Fixtures ----

@pytest.fixture
def mock_supabase():
    """Default mock Supabase with empty tables."""
    return MockSupabase()


@pytest.fixture
def mock_supabase_with_brand():
    """Mock Supabase with an existing brand."""
    return MockSupabase(table_data={
        "brands": [{
            "id": TEST_BRAND_ID,
            "user_id": TEST_USER_ID,
            "name": "Test Brand",
            "category": "fashion",
            "city": "Mumbai",
            "ig_handle": None,
            "ig_status": "disconnected",
            "manager_ig_status": "disconnected",
            "channel_priority": ["manager_dm", "email", "brand_dm"],
            "plan": "free",
            "created_at": "2026-01-01T00:00:00Z",
            "updated_at": "2026-01-01T00:00:00Z",
        }]
    })


@pytest.fixture
def client(mock_supabase):
    """Test client with mocked Supabase (no brand)."""
    with patch("app.dependencies.get_supabase_client", return_value=mock_supabase):
        with patch("app.dependencies.get_supabase_anon_client", return_value=mock_supabase):
            with patch("app.core.get_supabase_client", return_value=mock_supabase):
                from app.main import app
                yield TestClient(app)


@pytest.fixture
def authed_client(mock_supabase_with_brand):
    """Test client with mocked Supabase + existing brand."""
    with patch("app.dependencies.get_supabase_client", return_value=mock_supabase_with_brand):
        with patch("app.dependencies.get_supabase_anon_client", return_value=mock_supabase_with_brand):
            with patch("app.core.get_supabase_client", return_value=mock_supabase_with_brand):
                from app.main import app
                yield TestClient(app)


@pytest.fixture
def auth_headers():
    """Valid auth headers for testing."""
    return {"Authorization": "Bearer valid-token"}


# ---- Sample Data Factories ----

def make_influencer(**overrides):
    """Create a sample influencer dict."""
    data = {
        "id": "inf-001",
        "name": "Test Creator",
        "handle": "testcreator",
        "ig_link": "https://instagram.com/testcreator",
        "gender": "female",
        "city": "Mumbai",
        "state": "Maharashtra",
        "verified": False,
        "primary_category": "Fashion",
        "all_categories": ["Fashion", "Lifestyle"],
        "followers": 50000,
        "er": 3.5,
        "avg_likes": 1750,
        "avg_comments": 80,
        "avg_views": 25000,
        "tier": "micro",
        "email": "test@creator.com",
        "email_source": "bio_scrape",
        "bio_text": "Fashion blogger | Mumbai",
        "is_private": False,
        "enrichment_status": "enriched",
        "source": "reelax",
    }
    data.update(overrides)
    return data


def make_campaign(**overrides):
    """Create a sample campaign dict."""
    data = {
        "id": "campaign-001",
        "brand_id": "brand-123",
        "name": "Summer Launch 2026",
        "discovery_mode": "ai",
        "campaign_type": "product_review",
        "content_type": "1_reel_2_stories",
        "niche": "Fashion",
        "target_city": "Mumbai",
        "target_gender": "female",
        "follower_min": 5000,
        "follower_max": 200000,
        "er_min": 1.0,
        "budget_per_influencer_min": 5000,
        "budget_per_influencer_max": 15000,
        "budget_total": 100000,
        "reserved_budget": 0,
        "committed_budget": 0,
        "offer_type": "paid",
        "offer_details": "₹10K + free product",
        "status": "draft",
        "total_influencers": 0,
        "total_sent": 0,
        "total_replied": 0,
        "total_confirmed": 0,
        "total_rejected": 0,
        "total_ghosted": 0,
        "created_at": "2026-01-15T00:00:00Z",
        "updated_at": "2026-01-15T00:00:00Z",
    }
    data.update(overrides)
    return data


def make_conversation(**overrides):
    """Create a sample conversation dict."""
    data = {
        "id": "conv-001",
        "campaign_id": "campaign-001",
        "influencer_id": "inf-001",
        "brand_id": "brand-123",
        "outreach_channel": "manager_dm",
        "status": "queued",
        "version": 0,
        "current_offer": 10000,
        "negotiation_round": 0,
        "is_escalated": False,
        "human_took_over": False,
        "follow_up_count": 0,
        "created_at": "2026-01-15T00:00:00Z",
        "updated_at": "2026-01-15T00:00:00Z",
    }
    data.update(overrides)
    return data
