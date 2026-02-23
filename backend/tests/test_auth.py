"""Tests for auth and onboarding API."""
import pytest
from unittest.mock import patch, MagicMock


class TestHealthEndpoints:
    def test_root(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        data = resp.json()
        assert data["app"] == "InfluenceAI API"
        assert data["status"] == "running"
    
    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


class TestAuthMe:
    def test_me_without_auth(self, client):
        resp = client.get("/api/auth/me")
        assert resp.status_code in (401, 403)  # No token → reject
    
    def test_me_with_invalid_token(self, client):
        resp = client.get("/api/auth/me", headers={"Authorization": "Bearer bad-token"})
        assert resp.status_code == 401
    
    def test_me_with_valid_token_no_brand(self, client, auth_headers):
        """When auth works but no brand exists, should return user with no brand."""
        resp = client.get("/api/auth/me", headers=auth_headers)
        assert resp.status_code == 200
        data = resp.json()
        assert data["user_id"] == "11111111-1111-1111-1111-111111111111"
        assert data["onboarding_complete"] is False


class TestOnboarding:
    def test_create_brand_without_name(self, client, auth_headers):
        """Creating brand without name should fail validation."""
        resp = client.post("/api/auth/onboard", headers=auth_headers, json={
            "category": "fashion",
        })
        assert resp.status_code == 422  # Validation error - name required


# NOTE: Full CRUD tests (create brand, duplicate check, update brand) require
# proper Supabase mock state management. These are better as integration tests
# against a real Supabase instance. Core business logic is covered in
# test_state_machine.py and test_budget.py.
