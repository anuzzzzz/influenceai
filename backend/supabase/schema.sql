-- =====================================================
-- InfluenceAI — Full Database Schema
-- Run this in Supabase SQL Editor
-- =====================================================

-- =====================================================
-- AUTH & BRANDS
-- =====================================================

CREATE TABLE brands (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID REFERENCES auth.users(id) ON DELETE CASCADE,
    name            TEXT NOT NULL,
    category        TEXT,
    city            TEXT,
    website         TEXT,
    
    -- Brand Instagram account
    ig_handle       TEXT,
    ig_user_id      TEXT,
    ig_username     TEXT,
    ig_password_enc TEXT,
    ig_session      JSONB,
    ig_connected_at TIMESTAMPTZ,
    ig_status       TEXT DEFAULT 'disconnected',
    
    -- Manager's personal Instagram account (for outreach)
    manager_ig_username     TEXT,
    manager_ig_password_enc TEXT,
    manager_ig_session      JSONB,
    manager_ig_status       TEXT DEFAULT 'disconnected',
    manager_ig_connected_at TIMESTAMPTZ,
    
    -- Outreach preference
    preferred_outreach TEXT DEFAULT 'multi_channel',
    channel_priority JSONB DEFAULT '["manager_dm", "email", "brand_dm"]'::jsonb,
    
    -- Email sender config
    outreach_email          TEXT,
    outreach_email_name     TEXT,
    email_provider          TEXT DEFAULT 'resend',
    email_api_key_enc       TEXT,
    
    plan            TEXT DEFAULT 'free',
    created_at      TIMESTAMPTZ DEFAULT now(),
    updated_at      TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_brands_user_id ON brands(user_id);

-- =====================================================
-- INFLUENCER DATABASE
-- =====================================================

CREATE TABLE influencers (
    id              TEXT PRIMARY KEY,
    name            TEXT,
    handle          TEXT NOT NULL,
    ig_link         TEXT,
    ig_user_id      TEXT,
    gender          TEXT,
    language        TEXT,
    country         TEXT DEFAULT 'in',
    state           TEXT,
    city            TEXT,
    verified        BOOLEAN DEFAULT false,
    
    -- Categories
    primary_category TEXT,
    all_categories  TEXT[],
    
    -- Metrics
    followers       INTEGER,
    er              REAL,
    avg_likes       REAL,
    avg_comments    REAL,
    avg_views       REAL,
    view_rate       REAL,
    content_count   INTEGER,
    
    -- Tier
    tier            TEXT,
    
    -- Scoring
    match_score     REAL,
    
    -- Contact info
    email           TEXT,
    email_source    TEXT,
    phone           TEXT,
    whatsapp_number TEXT,
    bio_text        TEXT,
    bio_url         TEXT,
    profile_pic_url TEXT,
    is_private      BOOLEAN DEFAULT false,
    
    -- Enrichment tracking
    enriched_at     TIMESTAMPTZ,
    enrichment_status TEXT DEFAULT 'pending',
    
    -- Metadata
    source          TEXT DEFAULT 'reelax',
    imported_by     UUID,
    scraped_at      TIMESTAMPTZ DEFAULT now(),
    updated_at      TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_influencers_category ON influencers(primary_category);
CREATE INDEX idx_influencers_city ON influencers(city);
CREATE INDEX idx_influencers_state ON influencers(state);
CREATE INDEX idx_influencers_followers ON influencers(followers);
CREATE INDEX idx_influencers_er ON influencers(er);
CREATE INDEX idx_influencers_gender ON influencers(gender);
CREATE INDEX idx_influencers_tier ON influencers(tier);
CREATE INDEX idx_influencers_handle ON influencers(handle);

CREATE INDEX idx_influencers_search ON influencers 
    USING GIN (to_tsvector('english', coalesce(name,'') || ' ' || coalesce(handle,'')));

-- =====================================================
-- CAMPAIGNS
-- =====================================================

CREATE TABLE campaigns (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    brand_id        UUID REFERENCES brands(id) ON DELETE CASCADE,
    
    name            TEXT NOT NULL,
    discovery_mode  TEXT DEFAULT 'ai',
    campaign_type   TEXT,
    content_type    TEXT,
    niche           TEXT,
    target_city     TEXT,
    target_gender   TEXT,
    follower_min    INTEGER DEFAULT 5000,
    follower_max    INTEGER DEFAULT 200000,
    er_min          REAL DEFAULT 1.0,
    
    -- Budget
    budget_per_influencer_min  INTEGER,
    budget_per_influencer_max  INTEGER,
    budget_total     INTEGER,
    reserved_budget  INTEGER DEFAULT 0,
    committed_budget INTEGER DEFAULT 0,
    offer_type      TEXT,
    offer_details   TEXT,
    
    -- AI instructions
    special_instructions TEXT,
    brand_voice     TEXT,
    escalation_threshold INTEGER DEFAULT 3,
    outreach_channel TEXT DEFAULT 'multi_channel',
    
    -- Status
    status          TEXT DEFAULT 'draft',
    launched_at     TIMESTAMPTZ,
    completed_at    TIMESTAMPTZ,
    
    -- Stats (denormalized)
    total_influencers   INTEGER DEFAULT 0,
    total_sent          INTEGER DEFAULT 0,
    total_replied       INTEGER DEFAULT 0,
    total_confirmed     INTEGER DEFAULT 0,
    total_rejected      INTEGER DEFAULT 0,
    total_ghosted       INTEGER DEFAULT 0,
    
    created_at      TIMESTAMPTZ DEFAULT now(),
    updated_at      TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_campaigns_brand_id ON campaigns(brand_id);
CREATE INDEX idx_campaigns_status ON campaigns(status);

ALTER TABLE campaigns ADD CONSTRAINT budget_sanity
    CHECK (reserved_budget >= 0 AND committed_budget >= 0
           AND (budget_total IS NULL 
                OR reserved_budget + committed_budget <= budget_total));

-- =====================================================
-- CAMPAIGN <-> INFLUENCER (shortlist)
-- =====================================================

CREATE TABLE campaign_influencers (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id     UUID REFERENCES campaigns(id) ON DELETE CASCADE,
    influencer_id   TEXT REFERENCES influencers(id),
    
    source          TEXT DEFAULT 'ai',
    match_score     REAL,
    
    offered_amount  INTEGER,
    offered_details TEXT,
    
    status          TEXT DEFAULT 'approved',
    enrichment_status TEXT DEFAULT 'pending',
    
    created_at      TIMESTAMPTZ DEFAULT now(),
    UNIQUE(campaign_id, influencer_id)
);

-- =====================================================
-- CONVERSATIONS
-- =====================================================

CREATE TABLE conversations (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    campaign_id     UUID REFERENCES campaigns(id) ON DELETE CASCADE,
    influencer_id   TEXT REFERENCES influencers(id),
    brand_id        UUID REFERENCES brands(id),
    
    outreach_channel TEXT DEFAULT 'manager_dm',
    follow_request_sent BOOLEAN DEFAULT false,
    follow_request_accepted BOOLEAN DEFAULT false,
    follow_sent_at  TIMESTAMPTZ,
    email_sent      BOOLEAN DEFAULT false,
    dm_account_used TEXT,
    
    outreach_plan   JSONB,
    
    status          TEXT DEFAULT 'queued',
    version         INTEGER NOT NULL DEFAULT 0,
    
    -- Negotiation
    current_offer   INTEGER,
    influencer_ask  INTEGER,
    negotiation_round INTEGER DEFAULT 0,
    is_escalated    BOOLEAN DEFAULT false,
    escalation_reason TEXT,
    
    human_took_over BOOLEAN DEFAULT false,
    
    -- Timing
    dm_sent_at      TIMESTAMPTZ,
    first_reply_at  TIMESTAMPTZ,
    last_message_at TIMESTAMPTZ,
    confirmed_at    TIMESTAMPTZ,
    next_followup_at TIMESTAMPTZ,
    follow_up_count INTEGER DEFAULT 0,
    
    -- Final deal
    agreed_amount   INTEGER,
    agreed_details  TEXT,
    
    created_at      TIMESTAMPTZ DEFAULT now(),
    updated_at      TIMESTAMPTZ DEFAULT now(),
    UNIQUE(campaign_id, influencer_id)
);

CREATE INDEX idx_conversations_campaign ON conversations(campaign_id);
CREATE INDEX idx_conversations_brand ON conversations(brand_id);
CREATE INDEX idx_conversations_status ON conversations(status);

-- =====================================================
-- MESSAGES
-- =====================================================

CREATE TABLE messages (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    
    direction       TEXT NOT NULL,
    channel         TEXT NOT NULL DEFAULT 'ig_dm',
    content         TEXT NOT NULL,
    status          TEXT DEFAULT 'pending',
    
    sender_type     TEXT,
    sender_account  TEXT,
    
    -- AI metadata
    ai_model        TEXT,
    ai_prompt_tokens INTEGER,
    ai_response_tokens INTEGER,
    ai_raw_response JSONB,
    
    -- Instagram delivery
    ig_message_id   TEXT UNIQUE,
    
    -- Email delivery
    email_message_id TEXT,
    email_to        TEXT,
    email_subject   TEXT,
    
    -- Delivery status
    delivered       BOOLEAN DEFAULT false,
    delivered_at    TIMESTAMPTZ,
    read_at         TIMESTAMPTZ,
    bounced         BOOLEAN DEFAULT false,
    
    created_at      TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_messages_conversation ON messages(conversation_id, created_at);

-- Only one pending outbound per conversation (prevents duplicate sends)
CREATE UNIQUE INDEX one_pending_outbound
    ON messages(conversation_id)
    WHERE direction = 'outbound' AND status = 'pending';

-- =====================================================
-- DEALS
-- =====================================================

CREATE TABLE deals (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id),
    campaign_id     UUID REFERENCES campaigns(id),
    brand_id        UUID REFERENCES brands(id),
    influencer_id   TEXT REFERENCES influencers(id),
    
    agreed_amount   INTEGER,
    
    deliverables    JSONB,
    deliverables_text TEXT,
    
    content_deadline    DATE,
    reminder_sent       BOOLEAN DEFAULT false,
    reminder_sent_at    TIMESTAMPTZ,
    overdue_notified    BOOLEAN DEFAULT false,
    
    content_links       TEXT[],
    all_content_delivered BOOLEAN DEFAULT false,
    all_content_verified  BOOLEAN DEFAULT false,
    verified_at         TIMESTAMPTZ,
    
    payment_amount      INTEGER,
    payment_status      TEXT DEFAULT 'pending',
    payment_sent_at     TIMESTAMPTZ,
    payment_confirmed_at TIMESTAMPTZ,
    payment_method      TEXT,
    
    deal_status     TEXT DEFAULT 'active',
    completed_at    TIMESTAMPTZ,
    
    created_at      TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_deals_campaign ON deals(campaign_id);
CREATE INDEX idx_deals_brand ON deals(brand_id);

-- =====================================================
-- IDEMPOTENT JOB PROCESSING
-- =====================================================

CREATE TABLE processed_jobs (
    job_id          UUID PRIMARY KEY,
    job_type        TEXT,
    processed_at    TIMESTAMPTZ DEFAULT now()
);

-- =====================================================
-- DEAD LETTER QUEUE
-- =====================================================

CREATE TABLE dead_jobs (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    original_job_id UUID,
    job_type        TEXT,
    payload         JSONB,
    error_message   TEXT,
    retry_count     INTEGER,
    failed_at       TIMESTAMPTZ DEFAULT now(),
    reviewed        BOOLEAN DEFAULT false,
    reviewed_at     TIMESTAMPTZ
);

-- =====================================================
-- AUDIT LOG
-- =====================================================

CREATE TABLE audit_log (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    actor_type      TEXT,
    actor_id        TEXT,
    action          TEXT,
    resource_type   TEXT,
    resource_id     TEXT,
    details         JSONB,
    ip_address      TEXT,
    created_at      TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_audit_created ON audit_log(created_at);
CREATE INDEX idx_audit_actor ON audit_log(actor_id, action);

-- =====================================================
-- SYSTEM CONFIGURATION
-- =====================================================

CREATE TABLE system_config (
    key             TEXT PRIMARY KEY,
    value           JSONB,
    updated_at      TIMESTAMPTZ DEFAULT now()
);

INSERT INTO system_config (key, value)
VALUES 
    ('automation_enabled', 'true'::jsonb),
    ('ig_enabled', 'true'::jsonb),
    ('email_enabled', 'true'::jsonb);

-- =====================================================
-- ROW LEVEL SECURITY
-- =====================================================

ALTER TABLE brands ENABLE ROW LEVEL SECURITY;
ALTER TABLE campaigns ENABLE ROW LEVEL SECURITY;
ALTER TABLE conversations ENABLE ROW LEVEL SECURITY;
ALTER TABLE messages ENABLE ROW LEVEL SECURITY;
ALTER TABLE deals ENABLE ROW LEVEL SECURITY;
ALTER TABLE influencers ENABLE ROW LEVEL SECURITY;

-- Brands: own data only
CREATE POLICY brands_own ON brands FOR ALL
    USING (user_id = auth.uid());

CREATE POLICY campaigns_own ON campaigns FOR ALL
    USING (brand_id IN (SELECT id FROM brands WHERE user_id = auth.uid()));

CREATE POLICY conversations_own ON conversations FOR ALL
    USING (brand_id IN (SELECT id FROM brands WHERE user_id = auth.uid()));

CREATE POLICY messages_own ON messages FOR ALL
    USING (conversation_id IN (
        SELECT id FROM conversations 
        WHERE brand_id IN (SELECT id FROM brands WHERE user_id = auth.uid())
    ));

CREATE POLICY deals_own ON deals FOR ALL
    USING (brand_id IN (SELECT id FROM brands WHERE user_id = auth.uid()));

-- Influencers: read-only for all authenticated users
CREATE POLICY influencers_read ON influencers FOR SELECT
    USING (auth.role() = 'authenticated');

-- =====================================================
-- HELPER FUNCTIONS
-- =====================================================

-- Auto-update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER brands_updated_at
    BEFORE UPDATE ON brands
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER campaigns_updated_at
    BEFORE UPDATE ON campaigns
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER conversations_updated_at
    BEFORE UPDATE ON conversations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();

CREATE TRIGGER influencers_updated_at
    BEFORE UPDATE ON influencers
    FOR EACH ROW EXECUTE FUNCTION update_updated_at();
