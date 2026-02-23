// ---- Brand ----
export interface Brand {
  id: string
  user_id: string
  name: string
  category?: string
  city?: string
  website?: string
  ig_handle?: string
  ig_status: string
  manager_ig_status: string
  outreach_email?: string
  plan: string
  created_at: string
  updated_at: string
}

// ---- Influencer ----
export interface Influencer {
  id: string
  name?: string
  handle: string
  ig_link?: string
  gender?: string
  city?: string
  state?: string
  verified: boolean
  primary_category?: string
  all_categories?: string[]
  followers?: number
  er?: number
  avg_likes?: number
  avg_comments?: number
  avg_views?: number
  tier?: string
  email?: string
  bio_text?: string
  profile_pic_url?: string
  is_private: boolean
  enrichment_status: string
  source: string
  match_score?: number
}

export interface InfluencerSearchResponse {
  influencers: Influencer[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// ---- Campaign ----
export interface Campaign {
  id: string
  brand_id: string
  name: string
  discovery_mode: 'ai' | 'byo'
  campaign_type?: string
  content_type?: string
  niche?: string
  target_city?: string
  target_gender?: string
  follower_min: number
  follower_max: number
  status: 'draft' | 'active' | 'paused' | 'completed'
  budget_total?: number
  reserved_budget: number
  committed_budget: number
  offer_type?: string
  offer_details?: string
  total_influencers: number
  total_sent: number
  total_replied: number
  total_confirmed: number
  total_rejected: number
  total_ghosted: number
  created_at: string
  updated_at: string
}

// ---- Conversation ----
export interface Conversation {
  id: string
  campaign_id: string
  influencer_id: string
  status: string
  outreach_channel: string
  current_offer?: number
  influencer_ask?: number
  negotiation_round: number
  is_escalated: boolean
  human_took_over: boolean
  agreed_amount?: number
  agreed_details?: string
  follow_up_count: number
  // Joined
  influencer_name?: string
  influencer_handle?: string
  influencer_followers?: number
  influencer_profile_pic?: string
}

export interface Message {
  id: string
  conversation_id: string
  direction: 'inbound' | 'outbound'
  channel: string
  content: string
  status: string
  sender_type?: string
  delivered: boolean
  created_at: string
}

// ---- Kanban statuses ----
export const KANBAN_COLUMNS = [
  { key: 'queued', label: 'Queued', color: 'bg-gray-100' },
  { key: 'follow_sent', label: 'Follow Sent', color: 'bg-blue-50' },
  { key: 'dm_sent', label: 'DM Sent', color: 'bg-blue-100' },
  { key: 'email_sent', label: 'Email Sent', color: 'bg-blue-100' },
  { key: 'replied', label: 'Replied', color: 'bg-yellow-50' },
  { key: 'negotiating', label: 'Negotiating', color: 'bg-orange-50' },
  { key: 'escalated', label: 'Escalated ⚠️', color: 'bg-red-50' },
  { key: 'confirmed', label: 'Confirmed ✅', color: 'bg-green-50' },
  { key: 'rejected', label: 'Rejected', color: 'bg-gray-50' },
  { key: 'ghosted', label: 'Ghosted 👻', color: 'bg-gray-50' },
] as const
