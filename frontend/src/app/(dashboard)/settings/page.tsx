'use client'

import { useAuthStore } from '@/stores/auth'

export default function SettingsPage() {
  const { brand, user } = useAuthStore()

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-900">Settings</h1>

      <div className="mt-6 space-y-6">
        {/* Account */}
        <div className="rounded-lg border border-gray-200 bg-white p-5">
          <h2 className="font-semibold text-gray-900">Account</h2>
          <div className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-500">Email</span>
              <span className="text-gray-900">{user?.email}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">Plan</span>
              <span className="text-gray-900 capitalize">{brand?.plan || 'free'}</span>
            </div>
          </div>
        </div>

        {/* Brand */}
        <div className="rounded-lg border border-gray-200 bg-white p-5">
          <h2 className="font-semibold text-gray-900">Brand</h2>
          <div className="mt-3 space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-500">Name</span>
              <span className="text-gray-900">{brand?.name}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">Category</span>
              <span className="text-gray-900 capitalize">{brand?.category || '—'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">City</span>
              <span className="text-gray-900">{brand?.city || '—'}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-500">Instagram</span>
              <span className="text-gray-900">{brand?.ig_handle || '—'}</span>
            </div>
          </div>
        </div>

        {/* Instagram connection — Phase 4 */}
        <div className="rounded-lg border-2 border-dashed border-gray-300 p-5 text-center text-sm text-gray-400">
          🔗 Instagram account connection will be added in Phase 4
        </div>

        {/* Email setup — Phase 6 */}
        <div className="rounded-lg border-2 border-dashed border-gray-300 p-5 text-center text-sm text-gray-400">
          📧 Email outreach setup will be added in Phase 6
        </div>
      </div>
    </div>
  )
}
