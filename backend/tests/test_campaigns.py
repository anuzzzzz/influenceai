"""Tests for campaign API - validation and model tests."""
import pytest
from app.models.campaign import CampaignCreate


class TestCampaignValidation:
    def test_campaign_create_requires_name(self):
        """Campaign must have a name."""
        with pytest.raises(Exception):
            CampaignCreate(discovery_mode="ai")
    
    def test_campaign_create_with_defaults(self):
        """Campaign with just name and mode should get defaults."""
        c = CampaignCreate(name="Test Campaign", discovery_mode="ai")
        assert c.name == "Test Campaign"
        assert c.discovery_mode == "ai"
        assert c.target_gender == "any"
        assert c.follower_min == 5000
        assert c.follower_max == 200000
    
    def test_campaign_create_byo_mode(self):
        """BYO mode should work."""
        c = CampaignCreate(name="BYO Test", discovery_mode="byo")
        assert c.discovery_mode == "byo"
    
    def test_campaign_create_custom_budget(self):
        """Custom budget fields should be set."""
        c = CampaignCreate(
            name="Budget Test",
            discovery_mode="ai",
            budget_total=200000,
            budget_per_influencer_min=10000,
            budget_per_influencer_max=25000,
        )
        assert c.budget_total == 200000
        assert c.budget_per_influencer_min == 10000
        assert c.budget_per_influencer_max == 25000


class TestCampaignCreation:
    def test_create_campaign_endpoint_requires_auth(self, client):
        """Campaign creation without auth should fail."""
        resp = client.post("/api/campaigns", json={
            "name": "Test", "discovery_mode": "ai"
        })
        assert resp.status_code in (401, 403)

    def test_list_campaigns_requires_auth(self, client):
        """Listing campaigns without auth should fail."""
        resp = client.get("/api/campaigns")
        assert resp.status_code in (401, 403)


# NOTE: Full campaign CRUD integration tests (create, list, launch, pause)
# require proper Supabase mock or real instance. Core business logic 
# (budget, state machine) is covered in dedicated test files.
