'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { api } from '@/lib/api'

const NICHES = ['Fashion', 'Beauty', 'Food', 'Tech', 'Fitness', 'Travel', 'Lifestyle', 'Education', 'Entertainment']
const CITIES = ['Pan-India', 'Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai', 'Pune', 'Kolkata', 'Jaipur']
const CAMPAIGN_TYPES = [
  { value: 'product_review', label: 'Product Review' },
  { value: 'event', label: 'Event Invite' },
  { value: 'ambassador', label: 'Brand Ambassador' },
  { value: 'barter', label: 'Barter Only' },
]

export default function NewCampaignPage() {
  const router = useRouter()
  const [mode, setMode] = useState<'ai' | 'byo' | null>(null)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [form, setForm] = useState({
    name: '',
    campaign_type: 'product_review',
    content_type: '1_reel_2_stories',
    niche: '',
    target_city: 'Pan-India',
    target_gender: 'any',
    follower_min: 5000,
    follower_max: 200000,
    budget_per_influencer_min: 5000,
    budget_per_influencer_max: 15000,
    budget_total: 100000,
    offer_type: 'paid',
    offer_details: '',
    special_instructions: '',
    brand_voice: 'casual and friendly',
  })
  // BYO handles
  const [handlesText, setHandlesText] = useState('')

  const set = (key: string, value: any) => setForm({ ...form, [key]: value })

  const handleSubmit = async () => {
    if (!form.name.trim()) {
      setError('Campaign name is required')
      return
    }
    if (!mode) {
      setError('Choose a discovery mode')
      return
    }
    setError('')
    setSubmitting(true)

    try {
      const campaign = await api.createCampaign({
        ...form,
        discovery_mode: mode,
        name: form.name.trim(),
        offer_details: form.offer_details || undefined,
        special_instructions: form.special_instructions || undefined,
      })

      // If BYO mode, import the handles
      if (mode === 'byo' && handlesText.trim()) {
        const handles = handlesText
          .split(/[\n,]+/)
          .map((h: string) => h.trim().replace(/^@/, ''))
          .filter(Boolean)

        if (handles.length > 0) {
          await api.importHandles(handles, campaign.id)
        }
      }

      router.push(`/campaigns/${campaign.id}`)
    } catch (err: any) {
      setError(err.message || 'Failed to create campaign')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-900">Create Campaign</h1>

      {/* Step 1: Mode selection */}
      {!mode && (
        <div className="mt-6 space-y-3">
          <p className="text-sm font-medium text-gray-700">How do you want to find influencers?</p>
          <div className="grid grid-cols-2 gap-4">
            <button
              onClick={() => setMode('ai')}
              className="rounded-xl border-2 border-gray-200 p-5 text-left hover:border-brand-500 transition"
            >
              <span className="text-2xl">🤖</span>
              <h3 className="mt-2 font-semibold text-gray-900">AI Discover</h3>
              <p className="mt-1 text-xs text-gray-500">
                Describe your campaign, we find the best matches from our database.
              </p>
            </button>
            <button
              onClick={() => setMode('byo')}
              className="rounded-xl border-2 border-gray-200 p-5 text-left hover:border-brand-500 transition"
            >
              <span className="text-2xl">📋</span>
              <h3 className="mt-2 font-semibold text-gray-900">Bring Your Own</h3>
              <p className="mt-1 text-xs text-gray-500">
                Paste Instagram handles or upload a CSV. We'll enrich and reach out.
              </p>
            </button>
          </div>
        </div>
      )}

      {/* Campaign form */}
      {mode && (
        <div className="mt-6 space-y-5">
          <button
            onClick={() => setMode(null)}
            className="text-sm text-brand-600 hover:text-brand-700"
          >
            ← Change mode
          </button>

          {/* Campaign Name */}
          <div>
            <label className="block text-sm font-medium text-gray-700">Campaign Name *</label>
            <input
              type="text"
              value={form.name}
              onChange={(e) => set('name', e.target.value)}
              placeholder="e.g. Summer Launch 2026"
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-brand-500 focus:ring-1 focus:ring-brand-500 outline-none"
            />
          </div>

          {/* AI Discovery filters */}
          {mode === 'ai' && (
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700">Niche</label>
                <select
                  value={form.niche}
                  onChange={(e) => set('niche', e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none bg-white"
                >
                  <option value="">Any</option>
                  {NICHES.map((n) => <option key={n} value={n}>{n}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">City</label>
                <select
                  value={form.target_city}
                  onChange={(e) => set('target_city', e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none bg-white"
                >
                  {CITIES.map((c) => <option key={c} value={c}>{c}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Gender</label>
                <select
                  value={form.target_gender}
                  onChange={(e) => set('target_gender', e.target.value)}
                  className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none bg-white"
                >
                  <option value="any">Any</option>
                  <option value="female">Female</option>
                  <option value="male">Male</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700">Follower Range</label>
                <div className="mt-1 flex gap-2 items-center">
                  <input
                    type="number"
                    value={form.follower_min}
                    onChange={(e) => set('follower_min', Number(e.target.value))}
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none"
                    placeholder="Min"
                  />
                  <span className="text-gray-400">–</span>
                  <input
                    type="number"
                    value={form.follower_max}
                    onChange={(e) => set('follower_max', Number(e.target.value))}
                    className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none"
                    placeholder="Max"
                  />
                </div>
              </div>
            </div>
          )}

          {/* BYO: paste handles */}
          {mode === 'byo' && (
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Paste Instagram Handles
              </label>
              <textarea
                value={handlesText}
                onChange={(e) => setHandlesText(e.target.value)}
                rows={6}
                placeholder={"@creator1\n@creator2\n@creator3\n\nOr comma-separated: creator1, creator2, creator3"}
                className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none focus:border-brand-500 focus:ring-1 focus:ring-brand-500 font-mono"
              />
              <p className="mt-1 text-xs text-gray-500">
                {handlesText.split(/[\n,]+/).filter((h) => h.trim()).length} handles detected
              </p>
            </div>
          )}

          {/* Campaign type */}
          <div>
            <label className="block text-sm font-medium text-gray-700">Campaign Type</label>
            <select
              value={form.campaign_type}
              onChange={(e) => set('campaign_type', e.target.value)}
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none bg-white"
            >
              {CAMPAIGN_TYPES.map((t) => (
                <option key={t.value} value={t.value}>{t.label}</option>
              ))}
            </select>
          </div>

          {/* Budget */}
          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700">Budget per Influencer (₹)</label>
              <div className="mt-1 flex gap-2 items-center">
                <input
                  type="number"
                  value={form.budget_per_influencer_min}
                  onChange={(e) => set('budget_per_influencer_min', Number(e.target.value))}
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none"
                  placeholder="Min"
                />
                <span className="text-gray-400">–</span>
                <input
                  type="number"
                  value={form.budget_per_influencer_max}
                  onChange={(e) => set('budget_per_influencer_max', Number(e.target.value))}
                  className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none"
                  placeholder="Max"
                />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700">Total Budget Cap (₹)</label>
              <input
                type="number"
                value={form.budget_total}
                onChange={(e) => set('budget_total', Number(e.target.value))}
                className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none"
              />
            </div>
          </div>

          {/* Offer details */}
          <div>
            <label className="block text-sm font-medium text-gray-700">Offer Details</label>
            <input
              type="text"
              value={form.offer_details}
              onChange={(e) => set('offer_details', e.target.value)}
              placeholder="e.g. ₹10K + free product worth ₹2500"
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none"
            />
          </div>

          {/* Special instructions */}
          <div>
            <label className="block text-sm font-medium text-gray-700">Special Instructions (optional)</label>
            <textarea
              value={form.special_instructions}
              onChange={(e) => set('special_instructions', e.target.value)}
              rows={2}
              placeholder="e.g. Only female creators who do fashion reels"
              className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none"
            />
          </div>

          {error && <p className="text-sm text-red-600">{error}</p>}

          <button
            onClick={handleSubmit}
            disabled={submitting}
            className="w-full rounded-lg bg-brand-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-brand-700 transition disabled:opacity-50"
          >
            {submitting ? 'Creating...' : 'Create Campaign →'}
          </button>
        </div>
      )}
    </div>
  )
}
