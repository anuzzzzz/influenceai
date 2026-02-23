'use client'

import { useState, useEffect, useCallback } from 'react'
import { api } from '@/lib/api'
import type { Influencer, InfluencerSearchResponse } from '@/types'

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

export default function DiscoverPage() {
  const [results, setResults] = useState<InfluencerSearchResponse | null>(null)
  const [loading, setLoading] = useState(true)
  const [filters, setFilters] = useState({
    query: '',
    category: '',
    city: '',
    gender: '',
    tier: '',
    follower_min: '',
    follower_max: '',
    er_min: '',
    page: 1,
  })
  const [categories, setCategories] = useState<string[]>([])
  const [cities, setCities] = useState<string[]>([])

  // Load filter options
  useEffect(() => {
    api.getCategories().then((d) => setCategories(d.categories)).catch(() => {})
    api.getCities().then((d) => setCities(d.cities)).catch(() => {})
  }, [])

  const search = useCallback(async () => {
    setLoading(true)
    try {
      const params: Record<string, any> = { page: filters.page, page_size: 20 }
      if (filters.query) params.query = filters.query
      if (filters.category) params.category = filters.category
      if (filters.city) params.city = filters.city
      if (filters.gender) params.gender = filters.gender
      if (filters.tier) params.tier = filters.tier
      if (filters.follower_min) params.follower_min = Number(filters.follower_min)
      if (filters.follower_max) params.follower_max = Number(filters.follower_max)
      if (filters.er_min) params.er_min = Number(filters.er_min)

      const data = await api.searchInfluencers(params)
      setResults(data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }, [filters])

  useEffect(() => {
    search()
  }, [filters.page]) // eslint-disable-line

  const handleSearch = () => {
    setFilters({ ...filters, page: 1 })
    search()
  }

  const set = (key: string, value: string) => setFilters({ ...filters, [key]: value })

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900">Discover Influencers</h1>
      <p className="mt-1 text-sm text-gray-500">
        Browse and search our database of Indian influencers.
      </p>

      {/* Filters */}
      <div className="mt-4 rounded-lg border border-gray-200 bg-white p-4">
        <div className="flex gap-3 flex-wrap">
          <input
            type="text"
            value={filters.query}
            onChange={(e) => set('query', e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
            placeholder="Search by name or handle..."
            className="flex-1 min-w-[200px] rounded-lg border border-gray-300 px-3 py-2 text-sm outline-none"
          />
          <select value={filters.category} onChange={(e) => set('category', e.target.value)} className="rounded-lg border border-gray-300 px-3 py-2 text-sm bg-white">
            <option value="">All Categories</option>
            {categories.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          <select value={filters.city} onChange={(e) => set('city', e.target.value)} className="rounded-lg border border-gray-300 px-3 py-2 text-sm bg-white">
            <option value="">All Cities</option>
            {cities.map((c) => <option key={c} value={c}>{c}</option>)}
          </select>
          <select value={filters.tier} onChange={(e) => set('tier', e.target.value)} className="rounded-lg border border-gray-300 px-3 py-2 text-sm bg-white">
            <option value="">All Tiers</option>
            <option value="nano">Nano (&lt;10K)</option>
            <option value="micro">Micro (10K-50K)</option>
            <option value="mid">Mid (50K-200K)</option>
            <option value="macro">Macro (200K-1M)</option>
            <option value="mega">Mega (1M+)</option>
          </select>
          <button
            onClick={handleSearch}
            className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 transition"
          >
            Search
          </button>
        </div>
      </div>

      {/* Results */}
      {loading ? (
        <div className="mt-8 flex justify-center">
          <div className="h-6 w-6 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
        </div>
      ) : results && results.influencers.length > 0 ? (
        <>
          <p className="mt-4 text-sm text-gray-500">
            {results.total.toLocaleString()} influencers found · Page {results.page} of {results.total_pages}
          </p>
          <div className="mt-3 space-y-2">
            {results.influencers.map((inf: Influencer) => (
              <div
                key={inf.id}
                className="flex items-center gap-4 rounded-lg border border-gray-200 bg-white p-3 hover:shadow-sm transition"
              >
                {/* Avatar placeholder */}
                <div className="h-10 w-10 rounded-full bg-gray-200 flex items-center justify-center text-sm font-bold text-gray-500 shrink-0">
                  {(inf.name || inf.handle)?.[0]?.toUpperCase() || '?'}
                </div>

                {/* Info */}
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2">
                    <span className="font-medium text-gray-900 truncate">
                      {inf.name || inf.handle}
                    </span>
                    {inf.verified && <span title="Verified" className="text-blue-500">✓</span>}
                    {inf.tier && (
                      <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${TIER_COLORS[inf.tier] || ''}`}>
                        {inf.tier}
                      </span>
                    )}
                  </div>
                  <p className="text-xs text-gray-500">
                    @{inf.handle}
                    {inf.city && ` · ${inf.city}`}
                    {inf.primary_category && ` · ${inf.primary_category}`}
                  </p>
                </div>

                {/* Metrics */}
                <div className="flex gap-4 text-xs text-gray-500 shrink-0">
                  <div className="text-center">
                    <p className="font-semibold text-gray-900">{formatFollowers(inf.followers)}</p>
                    <p>Followers</p>
                  </div>
                  <div className="text-center">
                    <p className="font-semibold text-gray-900">{inf.er?.toFixed(1) || '—'}%</p>
                    <p>ER</p>
                  </div>
                  {inf.avg_views && (
                    <div className="text-center">
                      <p className="font-semibold text-gray-900">{formatFollowers(inf.avg_views)}</p>
                      <p>Avg Views</p>
                    </div>
                  )}
                </div>

                {/* Badges */}
                <div className="flex gap-1 shrink-0">
                  {inf.email && <span title="Email found" className="text-sm">📧</span>}
                  {inf.is_private && <span title="Private account" className="text-sm">🔒</span>}
                </div>
              </div>
            ))}
          </div>

          {/* Pagination */}
          <div className="mt-4 flex justify-center gap-2">
            <button
              onClick={() => setFilters({ ...filters, page: Math.max(1, filters.page - 1) })}
              disabled={filters.page <= 1}
              className="rounded-lg border border-gray-300 px-3 py-1.5 text-sm disabled:opacity-40"
            >
              ← Prev
            </button>
            <span className="px-3 py-1.5 text-sm text-gray-500">
              Page {results.page} / {results.total_pages}
            </span>
            <button
              onClick={() => setFilters({ ...filters, page: Math.min(results.total_pages, filters.page + 1) })}
              disabled={filters.page >= results.total_pages}
              className="rounded-lg border border-gray-300 px-3 py-1.5 text-sm disabled:opacity-40"
            >
              Next →
            </button>
          </div>
        </>
      ) : (
        <div className="mt-12 text-center text-sm text-gray-400">
          No influencers found. Try adjusting your filters.
        </div>
      )}
    </div>
  )
}
