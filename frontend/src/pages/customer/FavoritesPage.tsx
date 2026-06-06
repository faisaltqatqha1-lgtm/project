import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Heart, Star, Trash2 } from 'lucide-react'
import { api } from '../../api/client'

interface ProviderOffering {
  service_id: number
  name_ar: string
  display_title_ar?: string
  price_subtitle?: string
  price: string
}

interface Favorite {
  id: number
  provider: {
    id: number
    user: { first_name: string; last_name: string }
    average_rating: string
    hourly_rate: string
    work_city: string
    offered_services?: ProviderOffering[]
  }
}

export default function FavoritesPage() {
  const [favorites, setFavorites] = useState<Favorite[]>([])

  const load = () => {
    api.get('/auth/favorites/').then((r) => setFavorites(r.data.results || r.data)).catch(() => {})
  }

  useEffect(() => { load() }, [])

  const remove = async (id: number) => {
    await api.delete(`/auth/favorites/${id}/`)
    load()
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <h1 className="text-2xl font-bold">❤️ المفضلة</h1>
      <div className="grid gap-4 sm:grid-cols-2">
        {favorites.map((f) => (
          <div key={f.id} className="card">
            <div className="flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <Heart className="h-8 w-8 fill-red-500 text-red-500" />
                <div>
                  <p className="font-bold">
                    {f.provider.user.first_name} {f.provider.user.last_name}
                  </p>
                  <p className="text-sm text-slate-500">{f.provider.work_city}</p>
                </div>
              </div>
              <button type="button" onClick={() => remove(f.id)} className="text-red-500" aria-label="حذف">
                <Trash2 className="h-5 w-5" />
              </button>
            </div>
            <div className="mt-3 flex justify-between">
              <span className="flex items-center gap-1 text-amber-500">
                <Star className="h-4 w-4 fill-current" />
                {Number(f.provider.average_rating) > 0 ? f.provider.average_rating : '—'}
              </span>
              <span className="font-bold text-brand-600">{f.provider.hourly_rate} ر.س/ساعة</span>
            </div>
            {f.provider.offered_services && f.provider.offered_services.length > 0 ? (
              <div className="mt-3 flex flex-col gap-2">
                {f.provider.offered_services.map((svc) => {
                  const title = svc.display_title_ar || svc.name_ar
                  return (
                    <Link
                      key={svc.service_id}
                      to={`/app/orders/new?provider=${f.provider.id}&service=${svc.service_id}&price=${svc.price}`}
                      className="btn-primary w-full py-2 text-sm"
                    >
                      طلب {title} — {Number(svc.price).toFixed(2)} ر.س
                    </Link>
                  )
                })}
              </div>
            ) : (
              <Link to={`/app/workers`} className="btn-secondary mt-3 w-full py-2 text-sm">
                لا توجد خدمات مضافة — تصفح الحرفيين
              </Link>
            )}
          </div>
        ))}
      </div>
      {!favorites.length && (
        <div className="card py-12 text-center text-slate-500">
          <Heart className="mx-auto h-12 w-12 text-slate-300" />
          <p className="mt-4">لا يوجد حرفيون في المفضلة بعد</p>
          <Link to="/app/workers" className="btn-primary mt-4 inline-flex">تصفح الحرفيين</Link>
        </div>
      )}
    </div>
  )
}
