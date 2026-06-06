import { useEffect, useState } from 'react'
import { MapPin, Clock } from 'lucide-react'
import { useAuthStore } from '../../store/authStore'
import { api, fetchCurrentUser, formatApiError } from '../../api/client'

export default function ProviderSettings() {
  const { user, setUser } = useAuthStore()
  const profile = user?.profile
  const [city, setCity] = useState(profile?.work_city || 'الرياض')
  const [radius, setRadius] = useState(profile?.service_radius_km || 15)
  const [available, setAvailable] = useState(profile?.is_available ?? true)
  const [saved, setSaved] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    fetchCurrentUser().then(setUser).catch(() => {})
  }, [setUser])

  useEffect(() => {
    if (user?.profile) {
      setCity(user.profile.work_city || 'الرياض')
      setRadius(user.profile.service_radius_km ?? 15)
      setAvailable(user.profile.is_available ?? true)
    }
  }, [user])

  const save = async () => {
    setError('')
    try {
      const { data } = await api.patch('/auth/me/', {
        profile: { work_city: city, service_radius_km: radius, is_available: available },
      })
      setUser(data)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
    } catch (err) {
      setError(formatApiError(err, 'تعذر حفظ الإعدادات'))
    }
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">📍 إعدادات التوفر</h1>

      <div className="card space-y-4">
        <div>
          <label className="mb-1 flex items-center gap-2 text-sm font-medium">
            <MapPin className="h-4 w-4" /> المناطق / المدينة
          </label>
          <input className="input" value={city} onChange={(e) => setCity(e.target.value)} />
        </div>
        <div>
          <label className="mb-1 flex items-center gap-2 text-sm font-medium">
            <Clock className="h-4 w-4" /> نطاق العمل (كم)
          </label>
          <input type="number" min={1} max={100} className="input" value={radius}
            onChange={(e) => setRadius(Number(e.target.value))} />
        </div>
        <label className="flex items-center gap-3 cursor-pointer">
          <input type="checkbox" checked={available} onChange={(e) => setAvailable(e.target.checked)} className="h-5 w-5 rounded" />
          <span className="font-medium">متاح لاستقبال طلبات جديدة</span>
        </label>
        {error && <p className="text-sm text-red-500">{error}</p>}
        <button onClick={save} className="btn-primary w-full">
          {saved ? '✓ تم الحفظ' : 'حفظ الإعدادات'}
        </button>
      </div>
    </div>
  )
}
