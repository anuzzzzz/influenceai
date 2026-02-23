import './globals.css'
import type { Metadata } from 'next'
import { AuthProvider } from '@/components/auth-provider'

export const metadata: Metadata = {
  title: 'InfluenceAI — AI Influencer Marketing',
  description: 'Google AdWords for Influencers. AI-powered influencer discovery, outreach, and negotiation for Indian D2C brands.',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body className="min-h-screen bg-gray-50 text-gray-900 antialiased">
        <AuthProvider>
          {children}
        </AuthProvider>
      </body>
    </html>
  )
}
