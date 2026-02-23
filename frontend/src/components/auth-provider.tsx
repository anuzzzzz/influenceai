'use client'

import { useEffect } from 'react'
import { createClient } from '@/lib/supabase'
import { useAuthStore } from '@/stores/auth'
import { api } from '@/lib/api'

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const { setUser, setBrand, setLoading } = useAuthStore()

  useEffect(() => {
    const supabase = createClient()
    let mounted = true

    // Timeout: if auth takes > 3s, stop loading anyway
    const timeout = setTimeout(() => {
      if (mounted) setLoading(false)
    }, 3000)

    // Use getUser instead of getSession — more reliable
    supabase.auth.getUser().then(async ({ data: { user } }) => {
      if (!mounted) return
      clearTimeout(timeout)

      if (user) {
        setUser({ id: user.id, email: user.email || '' })
        try {
          const data = await api.getMe()
          if (mounted) setBrand(data.brand)
        } catch (e) {
          console.error('getMe failed:', e)
          if (mounted) setBrand(null)
        }
      }
      if (mounted) setLoading(false)
    }).catch((err) => {
      console.error('getUser failed:', err)
      if (mounted) setLoading(false)
    })

    const { data: { subscription } } = supabase.auth.onAuthStateChange(
      async (event, session) => {
        if (!mounted) return
        if (session?.user) {
          setUser({ id: session.user.id, email: session.user.email || '' })
          try {
            const data = await api.getMe()
            if (mounted) setBrand(data.brand)
          } catch {
            if (mounted) setBrand(null)
          }
        } else {
          setUser(null)
          setBrand(null)
        }
        setLoading(false)
      }
    )

    return () => {
      mounted = false
      clearTimeout(timeout)
      subscription.unsubscribe()
    }
  }, [setUser, setBrand, setLoading])

  return <>{children}</>
}