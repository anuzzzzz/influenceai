import { createClient } from './supabase'

const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

async function getAuthHeaders(): Promise<Record<string, string>> {
  const supabase = createClient()

  // Try getSession first, fall back to getUser
  let token: string | undefined

  try {
    const { data: { session } } = await supabase.auth.getSession()
    token = session?.access_token
  } catch (e) {
    console.warn('getSession failed, trying getUser:', e)
  }

  if (!token) {
    // Storage might have the token even if getSession hangs
    const storageKey = `sb-${process.env.NEXT_PUBLIC_SUPABASE_URL?.replace('https://', '').split('.')[0]}-auth-token`
    const stored = typeof window !== 'undefined' ? localStorage.getItem(storageKey) : null
    if (stored) {
      try {
        const parsed = JSON.parse(stored)
        token = parsed?.access_token
      } catch {}
    }
  }

  if (!token) {
    throw new Error('Not authenticated')
  }

  return {
    'Authorization': `Bearer ${token}`,
    'Content-Type': 'application/json',
  }
}

async function apiFetch(path: string, options: RequestInit = {}) {
  const headers = await getAuthHeaders()
  
  const res = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      ...headers,
      ...options.headers,
    },
  })
  
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: 'Request failed' }))
    throw new Error(error.detail || `HTTP ${res.status}`)
  }
  
  return res.json()
}

// ---- Auth ----
export const api = {
  getMe: () => apiFetch('/api/auth/me'),
  
  onboard: (data: { name: string; category?: string; city?: string; ig_handle?: string }) =>
    apiFetch('/api/auth/onboard', { method: 'POST', body: JSON.stringify(data) }),
  
  updateBrand: (data: Record<string, any>) =>
    apiFetch('/api/auth/brand', { method: 'PUT', body: JSON.stringify(data) }),
  
  // ---- Campaigns ----
  listCampaigns: (status?: string) =>
    apiFetch(`/api/campaigns${status ? `?status=${status}` : ''}`),
  
  getCampaign: (id: string) =>
    apiFetch(`/api/campaigns/${id}`),
  
  createCampaign: (data: Record<string, any>) =>
    apiFetch('/api/campaigns', { method: 'POST', body: JSON.stringify(data) }),
  
  updateCampaign: (id: string, data: Record<string, any>) =>
    apiFetch(`/api/campaigns/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  
  launchCampaign: (id: string) =>
    apiFetch(`/api/campaigns/${id}/launch`, { method: 'POST' }),
  
  pauseCampaign: (id: string) =>
    apiFetch(`/api/campaigns/${id}/pause`, { method: 'POST' }),
  
  getCampaignStats: (id: string) =>
    apiFetch(`/api/campaigns/${id}/stats`),

  matchInfluencers: (campaignId: string, limit: number = 50) =>
    apiFetch(`/api/campaigns/${campaignId}/match?limit=${limit}`, { method: 'POST' }),

  saveShortlist: (campaignId: string, influencerIds: string[]) =>
    apiFetch(`/api/campaigns/${campaignId}/shortlist`, {
      method: 'POST',
      body: JSON.stringify({ influencer_ids: influencerIds }),
    }),

  getShortlist: (campaignId: string) =>
    apiFetch(`/api/campaigns/${campaignId}/shortlist`),

  removeFromShortlist: (campaignId: string, influencerId: string) =>
    apiFetch(`/api/campaigns/${campaignId}/shortlist/${influencerId}`, { method: 'DELETE' }),

  // ---- Discovery ----
  searchInfluencers: (params: Record<string, any>) => {
    const qs = new URLSearchParams()
    for (const [key, val] of Object.entries(params)) {
      if (val !== undefined && val !== null && val !== '') {
        qs.set(key, String(val))
      }
    }
    return apiFetch(`/api/discover?${qs.toString()}`)
  },
  
  getInfluencer: (id: string) =>
    apiFetch(`/api/influencers/${id}`),
  
  importHandles: (handles: string[], campaignId?: string) =>
    apiFetch('/api/import/handles', {
      method: 'POST',
      body: JSON.stringify({ handles, campaign_id: campaignId }),
    }),
  
  getCategories: () => apiFetch('/api/discover/categories'),
  getCities: () => apiFetch('/api/discover/cities'),
  
  // ---- Admin ----
  toggleKillSwitch: (enabled: boolean) =>
    apiFetch('/api/admin/kill-switch', {
      method: 'POST',
      body: JSON.stringify({ enabled }),
    }),
  
  getSystemStatus: () => apiFetch('/api/admin/system-status'),
}
