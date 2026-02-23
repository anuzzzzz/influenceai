'use client'

import { useState, useEffect } from 'react'
import { useParams, useRouter } from 'next/navigation'
import { api } from '@/lib/api'
import type { Campaign, Influencer } from '@/types'

function formatFollowers(n?: number): string {
  if (!n) return '—'
  if (n >= 1000000) return `${(n / 1000000).toFixed(1)}M`
  if (n >= 1000) return `${(n / 1000).toFixed(0)}K`
  return String(n)
}

const TIER_COLORS: Record<string, string> = {
  nano: 'bg-gray-100 text-gray-700',
  micro: 'bg-blue-100 text-blue-700',
  mid: 'bg-purple-100 text-purple-700',
  macro: 'bg-orange-100 text-orange-700',
  mega: 'bg-red-100 text-red-700',
}

type MatchedInfluencer = Influencer & {
  match_score?: number
  match_reasons?: string[]
}

export default function CampaignDetailPage() {
  const { id } = useParams<{ id: string }>()
  const router = useRouter()
  const [campaign, setCampaign] = useState<Campaign | null>(null)
  const [loading, setLoading] = useState(true)
  const [actionLoading, setActionLoading] = useState(false)

  // Matching state
  const [matchResults, setMatchResults] = useState<MatchedInfluencer[]>([])
  const [matching, setMatching] = useState(false)
  const [selectedIds, setSelectedIds] = useState<Set<string>>(new Set())

  // Shortlist state
  const [shortlist, setShortlist] = useState<Influencer[]>([])
  const [shortlistLoaded, setShortlistLoaded] = useState(false)

  useEffect(() => {
    if (id) {
      api.getCampaign(id)
        .then(setCampaign)
        .catch(console.error)
        .finally(() => setLoading(false))
    }
  }, [id])

  // Load shortlist
  useEffect(() => {
    if (id && campaign && !shortlistLoaded) {
      api.getShortlist(id)
        .then((data: any) => {
          setShortlist(data.influencers || [])
          setShortlistLoaded(true)
        })
        .catch(console.error)
    }
  }, [id, campaign, shortlistLoaded])

  const handleMatch = async () => {
    if (!campaign) return
    setMatching(true)
    try {
      const data = await api.matchInfluencers(campaign.id, 50)
      setMatchResults(data.influencers || [])
      // Auto-select all
      setSelectedIds(new Set(data.influencers.map((i: any) => i.id)))
    } catch (err: any) {
      alert(err.message)
    } finally {
      setMatching(false)
    }
  }

  const toggleSelect = (influencerId: string) => {
    const next = new Set(selectedIds)
    if (next.has(influencerId)) {
      next.delete(influencerId)
    } else {
      next.add(influencerId)
    }
    setSelectedIds(next)
  }

  const selectAll = () => setSelectedIds(new Set(matchResults.map(i => i.id)))
  const selectNone = () => setSelectedIds(new Set())

  const handleSaveShortlist = async () => {
    if (!campaign || selectedIds.size === 0) return
    setActionLoading(true)
    try {
      await api.saveShortlist(campaign.id, Array.from(selectedIds))
      // Reload shortlist
      const data = await api.getShortlist(campaign.id)
      setShortlist(data.influencers || [])
      setMatchResults([]) // hide match results
      setShortlistLoaded(true)
    } catch (err: any) {
      alert(err.message)
    } finally {
      setActionLoading(false)
    }
  }

  const handleRemove = async (influencerId: string) => {
    if (!campaign) return
    await api.removeFromShortlist(campaign.id, influencerId)
    setShortlist(shortlist.filter(i => i.id !== influencerId))
  }

  const handleLaunch = async () => {
    if (!campaign) return
    if (!confirm(`Launch campaign with ${shortlist.length} influencers? This will create outreach conversations.`)) return
    setActionLoading(true)
    try {
      const result = await api.launchCampaign(campaign.id)
      setCampaign({ ...campaign, status: 'active' })
      alert(`Campaign launched! ${result.conversations_created} conversations created.`)
    } catch (err: any) {
      alert(err.message)
    } finally {
      setActionLoading(false)
    }
  }

  const handlePause = async () => {
    if (!campaign) return
    setActionLoading(true)
    try {
      await api.pauseCampaign(campaign.id)
      setCampaign({ ...campaign, status: 'paused' })
    } catch (err: any) {
      alert(err.message)
    } finally {
      setActionLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="flex justify-center py-12">
        <div className="h-6 w-6 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
      </div>
    )
  }

  if (!campaign) return <p className="text-gray-500">Campaign not found.</p>

  return (
    <div>
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <button onClick={() => router.push('/dashboard')} className="text-sm text-brand-600 hover:text-brand-700">
            ← Back
          </button>
          <h1 className="mt-1 text-2xl font-bold text-gray-900">{campaign.name}</h1>
          <p className="text-sm text-gray-500">
            {campaign.discovery_mode === 'byo' ? '📋 BYO' : '🤖 AI'}
            {campaign.niche && ` · ${campaign.niche}`}
            {campaign.target_city && ` · ${campaign.target_city}`}
            {` · `}
            <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${
              campaign.status === 'active' ? 'bg-green-100 text-green-700' :
              campaign.status === 'paused' ? 'bg-yellow-100 text-yellow-700' :
              'bg-gray-100 text-gray-700'
            }`}>{campaign.status}</span>
          </p>
        </div>

        <div className="flex gap-2">
          {campaign.status === 'draft' && shortlist.length > 0 && (
            <button onClick={handleLaunch} disabled={actionLoading}
              className="rounded-lg bg-green-600 px-4 py-2 text-sm font-medium text-white hover:bg-green-700 disabled:opacity-50">
              🚀 Launch ({shortlist.length} influencers)
            </button>
          )}
          {campaign.status === 'active' && (
            <button onClick={handlePause} disabled={actionLoading}
              className="rounded-lg bg-yellow-500 px-4 py-2 text-sm font-medium text-white hover:bg-yellow-600 disabled:opacity-50">
              ⏸ Pause
            </button>
          )}
        </div>
      </div>

      {/* Stats */}
      <div className="mt-4 grid grid-cols-2 gap-3 sm:grid-cols-4">
        {[
          { label: 'Shortlisted', value: shortlist.length, icon: '👥' },
          { label: 'DMs Sent', value: campaign.total_sent, icon: '📤' },
          { label: 'Replied', value: campaign.total_replied, icon: '💬' },
          { label: 'Confirmed', value: campaign.total_confirmed, icon: '✅' },
        ].map((s) => (
          <div key={s.label} className="rounded-lg border border-gray-200 bg-white p-3">
            <p className="text-xs text-gray-500">{s.icon} {s.label}</p>
            <p className="mt-1 text-xl font-bold text-gray-900">{s.value}</p>
          </div>
        ))}
      </div>

      {/* Budget bar */}
      {campaign.budget_total ? (
        <div className="mt-3 rounded-lg border border-gray-200 bg-white p-3">
          <div className="flex justify-between text-xs text-gray-500">
            <span>Budget: ₹{(campaign.budget_total / 1000).toFixed(0)}K</span>
            <span>Available: ₹{((campaign.budget_total - (campaign.reserved_budget || 0) - (campaign.committed_budget || 0)) / 1000).toFixed(0)}K</span>
          </div>
          <div className="mt-1.5 h-2 w-full rounded-full bg-gray-100 overflow-hidden">
            <div className="flex h-full">
              <div className="bg-green-500" style={{ width: `${((campaign.committed_budget || 0) / campaign.budget_total) * 100}%` }} />
              <div className="bg-yellow-400" style={{ width: `${((campaign.reserved_budget || 0) / campaign.budget_total) * 100}%` }} />
            </div>
          </div>
        </div>
      ) : null}

      {/* Draft: AI Matching */}
      {campaign.status === 'draft' && campaign.discovery_mode === 'ai' && matchResults.length === 0 && shortlist.length === 0 && (
        <div className="mt-6 rounded-lg border-2 border-dashed border-gray-300 p-8 text-center">
          <p className="text-lg font-semibold text-gray-700">🤖 AI Discovery</p>
          <p className="mt-1 text-sm text-gray-500">
            Find the best influencers matching your campaign criteria
          </p>
          <button onClick={handleMatch} disabled={matching}
            className="mt-4 rounded-lg bg-brand-600 px-6 py-2.5 text-sm font-semibold text-white hover:bg-brand-700 disabled:opacity-50">
            {matching ? 'Finding matches...' : 'Find Influencers →'}
          </button>
        </div>
      )}

      {/* Match Results (pre-approval) */}
      {matchResults.length > 0 && (
        <div className="mt-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-900">
              AI Matches ({matchResults.length})
            </h2>
            <div className="flex gap-2">
              <button onClick={selectAll} className="text-xs text-brand-600 hover:underline">Select all</button>
              <button onClick={selectNone} className="text-xs text-gray-500 hover:underline">Clear</button>
              <button onClick={handleSaveShortlist} disabled={actionLoading || selectedIds.size === 0}
                className="rounded-lg bg-brand-600 px-4 py-1.5 text-sm font-medium text-white hover:bg-brand-700 disabled:opacity-50">
                Save {selectedIds.size} to Shortlist
              </button>
            </div>
          </div>

          <div className="mt-3 space-y-2">
            {matchResults.map((inf) => (
              <div key={inf.id}
                onClick={() => toggleSelect(inf.id)}
                className={`flex items-center gap-3 rounded-lg border p-3 cursor-pointer transition ${
                  selectedIds.has(inf.id) ? 'border-brand-500 bg-brand-50' : 'border-gray-200 bg-white hover:bg-gray-50'
                }`}>
                {/* Checkbox */}
                <input type="checkbox" checked={selectedIds.has(inf.id)}
                  onChange={() => toggleSelect(inf.id)}
                  className="h-4 w-4 rounded border-gray-300 text-brand-600" />

                {/* Avatar */}
                <div className="h-9 w-9 rounded-full bg-gray-200 flex items-center justify-center text-sm font-bold text-gray-500 shrink-0">
                  {(inf.name || inf.handle)?.[0]?.toUpperCase() || '?'}
                </div>

                {/* Info */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-gray-900 text-sm truncate">{inf.name || inf.handle}</span>
                    {inf.tier && (
                      <span className={`rounded-full px-1.5 py-0.5 text-xs font-medium ${TIER_COLORS[inf.tier] || ''}`}>
                        {inf.tier}
                      </span>
                    )}
                    {/* Match score */}
                    <span className={`rounded-full px-2 py-0.5 text-xs font-bold ${
                      (inf.match_score || 0) >= 70 ? 'bg-green-100 text-green-700' :
                      (inf.match_score || 0) >= 50 ? 'bg-yellow-100 text-yellow-700' :
                      'bg-gray-100 text-gray-600'
                    }`}>
                      {inf.match_score}% match
                    </span>
                  </div>
                  <p className="text-xs text-gray-500 truncate">
                    @{inf.handle}
                    {inf.city && ` · ${inf.city}`}
                    {inf.match_reasons && inf.match_reasons.length > 0 && ` · ${inf.match_reasons.slice(0, 2).join(', ')}`}
                  </p>
                </div>

                {/* Metrics */}
                <div className="flex gap-3 text-xs text-gray-500 shrink-0">
                  <div className="text-center">
                    <p className="font-semibold text-gray-900">{formatFollowers(inf.followers)}</p>
                    <p>Followers</p>
                  </div>
                  <div className="text-center">
                    <p className="font-semibold text-gray-900">{inf.er?.toFixed(1)}%</p>
                    <p>ER</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Saved Shortlist */}
      {shortlist.length > 0 && matchResults.length === 0 && (
        <div className="mt-6">
          <div className="flex items-center justify-between">
            <h2 className="text-lg font-semibold text-gray-900">
              Shortlist ({shortlist.length})
            </h2>
            {campaign.status === 'draft' && (
              <button onClick={handleMatch} disabled={matching}
                className="text-sm text-brand-600 hover:underline">
                {matching ? 'Finding...' : '+ Find more influencers'}
              </button>
            )}
          </div>

          <div className="mt-3 space-y-2">
            {shortlist.map((inf) => (
              <div key={inf.id} className="flex items-center gap-3 rounded-lg border border-gray-200 bg-white p-3">
                <div className="h-9 w-9 rounded-full bg-gray-200 flex items-center justify-center text-sm font-bold text-gray-500 shrink-0">
                  {(inf.name || inf.handle)?.[0]?.toUpperCase() || '?'}
                </div>
                <div className="flex-1 min-w-0">
                  <span className="font-medium text-gray-900 text-sm">{inf.name || inf.handle}</span>
                  {inf.tier && (
                    <span className={`ml-2 rounded-full px-1.5 py-0.5 text-xs font-medium ${TIER_COLORS[inf.tier] || ''}`}>
                      {inf.tier}
                    </span>
                  )}
                  <p className="text-xs text-gray-500">
                    @{inf.handle}{inf.city && ` · ${inf.city}`}{inf.primary_category && ` · ${inf.primary_category}`}
                  </p>
                </div>
                <div className="flex gap-3 text-xs text-gray-500 shrink-0">
                  <div className="text-center">
                    <p className="font-semibold text-gray-900">{formatFollowers(inf.followers)}</p>
                    <p>Followers</p>
                  </div>
                  <div className="text-center">
                    <p className="font-semibold text-gray-900">{inf.er?.toFixed(1)}%</p>
                    <p>ER</p>
                  </div>
                </div>
                {campaign.status === 'draft' && (
                  <button onClick={() => handleRemove(inf.id)}
                    className="text-xs text-red-500 hover:text-red-700 shrink-0">
                    ✕
                  </button>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Active: Kanban placeholder */}
      {campaign.status === 'active' && (
        <div className="mt-6 rounded-lg border-2 border-dashed border-gray-300 p-8 text-center text-sm text-gray-400">
          📋 Kanban board with live conversations coming in Phase 5
        </div>
      )}
    </div>
  )
}
