import axios, { type AxiosError } from 'axios'
import { useAuthStore } from '../store/authStore'

const API_URL = import.meta.env.VITE_API_URL || '/api'

export const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
})

api.interceptors.request.use((config) => {
  const token = useAuthStore.getState().accessToken
  if (token) config.headers.Authorization = `Bearer ${token}`
  return config
})

api.interceptors.response.use(
  (r) => r,
  async (error: AxiosError) => {
    const original = error.config as typeof error.config & { _retry?: boolean }
    if (error.response?.status === 401 && original && !original._retry) {
      const refresh = useAuthStore.getState().refreshToken
      if (refresh) {
        original._retry = true
        try {
          const { data } = await axios.post(`${API_URL}/auth/token/refresh/`, { refresh })
          useAuthStore.getState().updateAccessToken(data.access)
          original.headers = original.headers || {}
          original.headers.Authorization = `Bearer ${data.access}`
          return api(original)
        } catch {
          useAuthStore.getState().logout()
          window.location.href = '/login'
        }
      } else {
        useAuthStore.getState().logout()
        window.location.href = '/login'
      }
    }
    return Promise.reject(error)
  }
)

export function formatApiError(err: unknown, fallback = 'حدث خطأ'): string {
  const data = (err as { response?: { data?: unknown } })?.response?.data
  if (!data) return fallback
  if (typeof data === 'string') {
    if (data.includes('TypeError') || data.includes('<!DOCTYPE') || data.includes('<html')) {
      return 'خطأ في الخادم — أعد المحاولة أو تواصل مع الدعم'
    }
    return data.length > 200 ? fallback : data
  }
  if (typeof data !== 'object') return fallback
  const record = data as Record<string, unknown>
  if (typeof record.detail === 'string') return record.detail
  const parts: string[] = []
  for (const [key, val] of Object.entries(record)) {
    if (Array.isArray(val)) parts.push(`${key}: ${val.join(' ')}`)
    else if (typeof val === 'string') parts.push(val)
  }
  return parts.length ? parts.join(' — ') : fallback
}

export async function fetchCurrentUser() {
  const { data } = await api.get('/auth/me/')
  return data
}

export interface ServiceCategory {
  id: number
  slug: string
  name_ar: string
  name_en: string
  icon: string
  color: string
  services_count: number
}

export interface UserProfile {
  work_city?: string
  service_radius_km?: number
  is_available?: boolean
  average_rating?: string
  hourly_rate?: string
  address?: string
  city?: string
}

export interface User {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  role: 'customer' | 'provider' | 'admin'
  avatar?: string
  preferred_language: string
  profile?: UserProfile
}

export interface Order {
  id: number
  order_number: string
  title: string
  status: string
  status_display: string
  city: string
  estimated_price: string
  final_price?: string | null
  scheduled_at: string
  is_urgent: boolean
  is_rated?: boolean
  can_rate?: boolean
  provider_payout?: string | null
  description?: string
  address?: string
  service_detail?: { name_ar: string }
  provider_detail?: { user: { first_name: string; last_name: string }; average_rating: string }
}
