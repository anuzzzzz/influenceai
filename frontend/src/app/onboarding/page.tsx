'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { useAuthStore } from '@/stores/auth'
import { api } from '@/lib/api'

const CATEGORIES = [
  'Fashion', 'Beauty', 'Food', 'Tech', 'Fitness',
  'Travel', 'Lifestyle', 'Education', 'Entertainment', 'Other',
]

const CITIES = [
  'Mumbai', 'Delhi', 'Bangalore', 'Hyderabad', 'Chennai',
  'Pune', 'Kolkata', 'Ahmedabad', 'Jaipur', 'Pan-India',
]

export default function OnboardingPage() {
  const { user, isOnboarded, isLoading, setBrand } = useAuthStore()
  const router = useRouter()
  const [form, setForm] = useState({
    name: '',
    category: '',
    city: '',
    website: '',
    ig_handle: '',
  })
  const [error, setError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  if (isLoading) {
    return (
      <div className="flex min-h-screen items-center justify-center">
        <div className="h-8 w-8 animate-spin rounded-full border-4 border-brand-500 border-t-transparent" />
      </div>
    )
  }

  if (!user) {
    router.push('/login')
    return null
  }

  if (isOnboarded) {
    router.push('/dashboard')
    return null
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!form.name.trim()) {
      setError('Brand name is required')
      return
    }
    setError('')
    setSubmitting(true)

    try {
      const brand = await api.onboard({
        name: form.name.trim(),
        category: form.category || undefined,
        city: form.city || undefined,
        ig_handle: form.ig_handle.trim() || undefined,
      })
      setBrand(brand)
      router.push('/dashboard')
    } catch (err: any) {
      setError(err.message || 'Something went wrong')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-lg">
        <div className="rounded-xl bg-white p-8 shadow-sm border border-gray-200">
          <h1 className="text-2xl font-bold text-gray-900">Set up your brand</h1>
          <p className="mt-1 text-sm text-gray-500">
            Takes 2 minutes. You can change everything later.
          </p>

          <form onSubmit={handleSubmit} className="mt-6 space-y-5">
            {/* Brand Name */}
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Brand Name *
              </label>
              <input
                type="text"
                value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                placeholder="e.g. Saskia Fashion"
                className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-brand-500 focus:ring-1 focus:ring-brand-500 outline-none"
              />
            </div>

            {/* Category */}
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Category
              </label>
              <select
                value={form.category}
                onChange={(e) => setForm({ ...form, category: e.target.value })}
                className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-brand-500 focus:ring-1 focus:ring-brand-500 outline-none bg-white"
              >
                <option value="">Select category</option>
                {CATEGORIES.map((c) => (
                  <option key={c} value={c.toLowerCase()}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            {/* City */}
            <div>
              <label className="block text-sm font-medium text-gray-700">
                City
              </label>
              <select
                value={form.city}
                onChange={(e) => setForm({ ...form, city: e.target.value })}
                className="mt-1 block w-full rounded-lg border border-gray-300 px-3 py-2 text-sm focus:border-brand-500 focus:ring-1 focus:ring-brand-500 outline-none bg-white"
              >
                <option value="">Select city</option>
                {CITIES.map((c) => (
                  <option key={c} value={c}>
                    {c}
                  </option>
                ))}
              </select>
            </div>

            {/* Instagram Handle */}
            <div>
              <label className="block text-sm font-medium text-gray-700">
                Instagram Handle
              </label>
              <div className="relative mt-1">
                <span className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 text-sm">
                  @
                </span>
                <input
                  type="text"
                  value={form.ig_handle}
                  onChange={(e) => setForm({ ...form, ig_handle: e.target.value })}
                  placeholder="your_brand"
                  className="block w-full rounded-lg border border-gray-300 pl-8 pr-3 py-2 text-sm focus:border-brand-500 focus:ring-1 focus:ring-brand-500 outline-none"
                />
              </div>
            </div>

            {error && (
              <p className="text-sm text-red-600">{error}</p>
            )}

            <button
              type="submit"
              disabled={submitting}
              className="w-full rounded-lg bg-brand-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-brand-700 transition disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {submitting ? 'Setting up...' : 'Continue to Dashboard →'}
            </button>
          </form>
        </div>
      </div>
    </div>
  )
}
