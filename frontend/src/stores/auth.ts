import { create } from 'zustand'

interface Brand {
  id: string
  name: string
  category?: string
  city?: string
  ig_handle?: string
  ig_status: string
  plan: string
}

interface AuthState {
  user: { id: string; email: string } | null
  brand: Brand | null
  isLoading: boolean
  isOnboarded: boolean
  setUser: (user: { id: string; email: string } | null) => void
  setBrand: (brand: Brand | null) => void
  setLoading: (loading: boolean) => void
  reset: () => void
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  brand: null,
  isLoading: true,
  isOnboarded: false,
  setUser: (user) => set({ user }),
  setBrand: (brand) => set({ brand, isOnboarded: !!brand }),
  setLoading: (isLoading) => set({ isLoading }),
  reset: () => set({ user: null, brand: null, isLoading: false, isOnboarded: false }),
}))
