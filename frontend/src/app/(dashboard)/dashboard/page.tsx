'use client'

import { useState, useEffect } from 'react'
import { api } from '@/lib/api'
import Link from 'next/link'
import type { Campaign } from '@/types'

const STATUS_BADGE: Record<string, string> = {
  draft: 'bg-gray-100 text-gray-700',
  active: 'bg-green-100 text-green-700',
  paused: 'bg-yellow-100 text-yellow-700',
  completed: 'bg-blue-100 text-blue-700',
}

export default function DashboardPage() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.listCampaigns()
      .then((data) => setCampaigns(data))
      .catch(console.error)
      .finally(() => setLoading(false))
  }, [])

  return (
    <div>
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Campaigns</h1>
        <Link
          href="/campaigns/new"
          className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 transition"
        >
          + New Campaign
        </Link>
      </div>

      {loading ? (
        <div className="mt-8 flex justify-center">
          <div className="h-6 w-6 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
        </div>
      ) : campaigns.length === 0 ? (
        <div className="mt-12 text-center">
          <p className="text-4xl">🚀</p>
          <h2 className="mt-3 text-lg font-semibold text-gray-700">
            No campaigns yet
          </h2>
          <p className="mt-1 text-sm text-gray-500">
            Create your first campaign to start reaching influencers.
          </p>
          <Link
            href="/campaigns/new"
            className="mt-4 inline-block rounded-lg bg-brand-600 px-5 py-2.5 text-sm font-medium text-white hover:bg-brand-700 transition"
          >
            Create Campaign
          </Link>
        </div>
      ) : (
        <div className="mt-6 space-y-3">
          {campaigns.map((c) => (
            <Link
              key={c.id}
              href={`/campaigns/${c.id}`}
              className="block rounded-lg border border-gray-200 bg-white p-4 hover:shadow-sm transition"
            >
              <div className="flex items-center justify-between">
                <div>
                  <h3 className="font-semibold text-gray-900">{c.name}</h3>
                  <p className="mt-0.5 text-sm text-gray-500">
                    {c.discovery_mode === 'byo' ? '📋 Bring Your Own' : '🤖 AI Discovery'}
                    {c.niche && ` · ${c.niche}`}
                    {c.target_city && ` · ${c.target_city}`}
                  </p>
                </div>
                <span
                  className={`rounded-full px-2.5 py-0.5 text-xs font-medium ${
                    STATUS_BADGE[c.status] || 'bg-gray-100 text-gray-700'
                  }`}
                >
                  {c.status}
                </span>
              </div>

              {/* Stats row */}
              {c.status !== 'draft' && (
                <div className="mt-3 flex gap-4 text-xs text-gray-500">
                  <span>📤 {c.total_sent} sent</span>
                  <span>💬 {c.total_replied} replied</span>
                  <span>✅ {c.total_confirmed} confirmed</span>
                  {c.budget_total && (
                    <span>
                      💰 ₹{(c.committed_budget / 1000).toFixed(0)}K / ₹{(c.budget_total / 1000).toFixed(0)}K
                    </span>
                  )}
                </div>
              )}
            </Link>
          ))}
        </div>
      )}
    </div>
  )
}
