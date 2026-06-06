import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { Star, Clock, Briefcase, CheckCircle } from 'lucide-react'
import { api } from '../../api/client'

interface ProviderRow {
  id: number
  name: string
  price: number
  rating: number
  duration_days: number
  duration_label: string
  completed_jobs: number
  badge: string
  match_score: number
}

export default function ComparePage() {
  const [params, setParams] = useSearchParams()
  const category = params.get('category') || 'painter'
  const [providers, setProviders] = useState<ProviderRow[]>([])
  const [city, setCity] = useState('')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    setLoading(true)
    api.get('/services/compare/', { params: { category, city: city || undefined } })
      .then((r) => setProviders(r.data.providers || []))
      .finally(() => setLoading(false))
  }, [category, city])

  const categories = [
    { slug: 'painter', label: 'دهان 🎨' },
    { slug: 'plumber', label: 'سباكة 🚿' },
    { slug: 'electrician', label: 'كهرباء ⚡' },
    { slug: 'carpenter', label: 'نجارة 🪵' },
  ]

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold">⚖️ مقارنة الحرفيين</h1>
        <p className="text-slate-500">قارن السعر والتقييم ومدة التنفيذ قبل الحجز</p>
      </div>

      <div className="flex flex-wrap gap-2">
        {categories.map((c) => (
          <button
            key={c.slug}
            onClick={() => setParams({ category: c.slug })}
            className={`rounded-full px-4 py-2 text-sm font-medium transition ${
              category === c.slug
                ? 'bg-brand-600 text-white'
                : 'bg-slate-100 dark:bg-slate-800'
            }`}
          >
            {c.label}
          </button>
        ))}
      </div>

      <input
        className="input max-w-xs"
        placeholder="المدينة..."
        value={city}
        onChange={(e) => setCity(e.target.value)}
      />

      {loading ? (
        <p className="text-center py-12 text-slate-500">جاري التحميل...</p>
      ) : (
        <div className="card overflow-x-auto p-0">
          <table className="w-full min-w-[600px] text-sm">
            <thead>
              <tr className="border-b border-slate-200 bg-slate-50 dark:border-slate-700 dark:bg-slate-800">
                <th className="p-4 text-start font-bold">الحرفي</th>
                <th className="p-4 font-bold">السعر</th>
                <th className="p-4 font-bold">التقييم</th>
                <th className="p-4 font-bold">مدة التنفيذ</th>
                <th className="p-4 font-bold">عدد الأعمال</th>
                <th className="p-4 font-bold"></th>
              </tr>
            </thead>
            <tbody>
              {providers.map((p, i) => (
                <tr
                  key={p.id}
                  className={`border-b border-slate-100 dark:border-slate-800 ${
                    i === 0 ? 'bg-emerald-50/50 dark:bg-emerald-950/20' : ''
                  }`}
                >
                  <td className="p-4">
                    <div className="flex items-center gap-2">
                      <div className="flex h-10 w-10 items-center justify-center rounded-full bg-brand-100 font-bold text-brand-700">
                        {p.name[0]}
                      </div>
                      <div>
                        <p className="font-bold">{p.name}</p>
                        {i === 0 && (
                          <span className="text-xs text-emerald-600">الأفضل ⭐</span>
                        )}
                      </div>
                    </div>
                  </td>
                  <td className="p-4 text-center font-bold text-brand-600">{p.price} ر.س</td>
                  <td className="p-4 text-center">
                    <span className="inline-flex items-center gap-1 text-amber-500">
                      <Star className="h-4 w-4 fill-current" /> {p.rating}
                    </span>
                  </td>
                  <td className="p-4 text-center">
                    <span className="inline-flex items-center gap-1">
                      <Clock className="h-4 w-4" /> {p.duration_label}
                    </span>
                  </td>
                  <td className="p-4 text-center">
                    <span className="inline-flex items-center gap-1">
                      <Briefcase className="h-4 w-4" /> {p.completed_jobs}
                    </span>
                  </td>
                  <td className="p-4">
                    <Link
                      to={`/app/orders/new?provider=${p.id}&category=${category}&price=${p.price}`}
                      className="btn-primary whitespace-nowrap py-2 text-xs"
                    >
                      <CheckCircle className="h-4 w-4" /> احجز الآن
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {!providers.length && (
            <p className="p-8 text-center text-slate-500">لا يوجد حرفيون في هذه الفئة حالياً</p>
          )}
        </div>
      )}
    </div>
  )
}
