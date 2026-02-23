'use client'

import { useAuthStore } from '@/stores/auth'
import { useRouter } from 'next/navigation'
import { useEffect } from 'react'
import Link from 'next/link'

export default function HomePage() {
  const { user, isOnboarded, isLoading } = useAuthStore()
  const router = useRouter()

  useEffect(() => {
    if (!isLoading && user && isOnboarded) {
      router.push('/dashboard')
    }
  }, [user, isOnboarded, isLoading, router])

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
      </div>
    )
  }

  return (
    <div className="flex min-h-screen flex-col">
      {/* Nav */}
      <nav className="flex items-center justify-between px-6 py-4 border-b border-gray-200 bg-white">
        <span className="text-xl font-bold text-brand-700">InfluenceAI</span>
        <div className="flex gap-3">
          {user ? (
            <Link
              href={isOnboarded ? '/dashboard' : '/onboarding'}
              className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 transition"
            >
              {isOnboarded ? 'Dashboard' : 'Complete Setup'}
            </Link>
          ) : (
            <Link
              href="/login"
              className="rounded-lg bg-brand-600 px-4 py-2 text-sm font-medium text-white hover:bg-brand-700 transition"
            >
              Get Started
            </Link>
          )}
        </div>
      </nav>

      {/* Hero */}
      <main className="flex flex-1 flex-col items-center justify-center px-6 text-center">
        <div className="max-w-2xl">
          <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
            Google AdWords for{' '}
            <span className="text-brand-600">Influencers</span>
          </h1>
          <p className="mt-4 text-lg text-gray-600">
            AI discovers influencers, reaches out via DM & email, negotiates rates,
            and manages your campaign — all on autopilot.
          </p>
          <p className="mt-2 text-sm text-gray-500">
            Built for Indian D2C brands. 100K+ influencer database. Multi-channel outreach.
          </p>

          <div className="mt-8 flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
            <Link
              href="/login"
              className="rounded-lg bg-brand-600 px-6 py-3 text-base font-semibold text-white shadow hover:bg-brand-700 transition"
            >
              Start Free Campaign →
            </Link>
            <Link
              href="/login"
              className="rounded-lg border border-gray-300 px-6 py-3 text-base font-semibold text-gray-700 hover:bg-gray-50 transition"
            >
              Browse Influencers
            </Link>
          </div>

          {/* Feature pills */}
          <div className="mt-12 flex flex-wrap justify-center gap-3">
            {[
              '🤖 AI Discovery',
              '📩 Auto DM Outreach',
              '📧 Email Campaigns',
              '💰 Budget Control',
              '🤝 AI Negotiation',
              '📋 Bring Your Own List',
            ].map((feat) => (
              <span
                key={feat}
                className="rounded-full bg-white px-4 py-2 text-sm text-gray-700 shadow-sm border border-gray-200"
              >
                {feat}
              </span>
            ))}
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 px-6 py-4 text-center text-sm text-gray-500">
        InfluenceAI © 2026
      </footer>
    </div>
  )
}
