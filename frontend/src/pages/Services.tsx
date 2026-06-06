import { useEffect, useState } from 'react'
import { useSearchParams, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Search, Star, MapPin, Zap } from 'lucide-react'
import { api, formatApiError, type ServiceCategory } from '../api/client'
import { useAuthStore } from '../store/authStore'

interface ProviderOffering {
  id: number
  service_id: number
  name_ar: string
  display_title_ar?: string
  offer_title_ar?: string
  price_subtitle?: string
  name_en: string
  price: string
  description?: string
  category_slug?: string
  provider_id: number
  provider_name: string
  work_city: string
  average_rating: string
  is_available: boolean
  kyc_status?: string
}

interface Provider {
  id: number
  user: { first_name: string; last_name: string; avatar?: string }
  provider_name?: string
  average_rating: string
  hourly_rate: string
  work_city: string
  completed_jobs: number
  badge_tier: string
  is_available: boolean
  kyc_status?: string
  offered_services: ProviderOffering[]
}

function groupByProvider(items: ProviderOffering[]): Provider[] {
  const map = new Map<number, Provider>()
  for (const item of items) {
    let p = map.get(item.provider_id)
    if (!p) {
      const [first = '', ...rest] = (item.provider_name || '').split(' ')
      p = {
        id: item.provider_id,
        user: { first_name: first, last_name: rest.join(' ') },
        provider_name: item.provider_name,
        average_rating: item.average_rating,
        hourly_rate: '0',
        work_city: item.work_city,
        completed_jobs: 0,
        badge_tier: 'bronze',
        is_available: item.is_available,
        kyc_status: item.kyc_status,
        offered_services: [],
      }
      map.set(item.provider_id, p)
    }
    const { provider_id, provider_name, work_city, average_rating, is_available, kyc_status, ...offering } = item
    p.offered_services.push(offering as ProviderOffering)
  }
  return Array.from(map.values())
}

export default function Services({ embedded = false }: { embedded?: boolean }) {
  const { t, i18n } = useTranslation()
  const isAr = i18n.language === 'ar'
  const [params] = useSearchParams()
  const isAuth = useAuthStore((s) => s.isAuthenticated)
  const basePath = embedded ? '/app/workers' : '/services'
  const orderBase = embedded ? '/app/orders/new' : '/app/orders/new'

  const [categories, setCategories] = useState<ServiceCategory[]>([])
  const [providers, setProviders] = useState<Provider[]>([])
  const [search, setSearch] = useState('')
  const [city, setCity] = useState('')
  const [loading, setLoading] = useState(false)
  const [favBusy, setFavBusy] = useState<number | null>(null)

  useEffect(() => {
    api.get('/services/categories/').then((r) => setCategories(r.data.results || r.data))
  }, [])

  useEffect(() => {
    const q: Record<string, string> = {}
    const cat = params.get('category')
    if (cat) q.category = cat
    if (city) q.city = city
    setLoading(true)
    api.get('/services/marketplace/', { params: q })
      .then((r) => {
        const items: ProviderOffering[] = r.data.results || r.data || []
        let grouped = groupByProvider(items)
        if (search.trim()) {
          const s = search.trim().toLowerCase()
          grouped = grouped.filter(
            (p) =>
              (p.provider_name || '').toLowerCase().includes(s) ||
              p.offered_services.some(
                (svc) =>
                  svc.name_ar.includes(search) ||
                  (svc.price_subtitle || '').includes(search)
              )
          )
        }
        setProviders(grouped)
      })
      .catch(() => {
        api.get('/auth/providers/search/', { params: { ...q, ...(cat ? { category: cat } : {}) } })
          .then((r) => setProviders(r.data.results || r.data))
          .catch(() => setProviders([]))
      })
      .finally(() => setLoading(false))
  }, [params, search, city])

  const activeCategory = params.get('category')

  const addFavorite = async (providerId: number) => {
    if (!isAuth()) return
    setFavBusy(providerId)
    try {
      await api.post('/auth/favorites/', { provider_id: providerId })
      alert('تمت الإضافة للمفضلة')
    } catch (err) {
      alert(formatApiError(err, 'تعذر الإضافة'))
    } finally {
      setFavBusy(null)
    }
  }

  const providerDisplayName = (p: Provider) =>
    p.provider_name || `${p.user.first_name} ${p.user.last_name}`.trim()

  return (
    <div className={`mx-auto max-w-7xl ${embedded ? '' : 'px-4 pt-24 pb-16 sm:px-6'}`}>
      <h1 className="mb-2 text-3xl font-bold">{t('services')}</h1>
      <p className="mb-8 text-slate-500">تصفح خدمات الحرفيين واطلب مباشرة</p>

      <div className="mb-8 flex flex-wrap gap-4">
        <div className="relative flex-1 min-w-[200px]">
          <Search className="absolute start-3 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-400" />
          <input className="input ps-10" placeholder={t('search')} value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
        <input className="input w-48" placeholder="المدينة" value={city} onChange={(e) => setCity(e.target.value)} />
      </div>

      <div className="mb-10 flex flex-wrap gap-2">
        <Link
          to={basePath}
          className={`rounded-full border px-4 py-1.5 text-sm font-medium transition ${
            !activeCategory ? 'border-brand-500 bg-brand-50 text-brand-700 dark:bg-brand-950' : ''
          }`}
        >
          الكل
        </Link>
        {categories.map((cat) => (
          <Link
            key={cat.id}
            to={`${basePath}?category=${cat.slug}`}
            className="rounded-full border px-4 py-1.5 text-sm font-medium transition hover:border-brand-500 hover:bg-brand-50 dark:hover:bg-brand-950"
            style={{ borderColor: activeCategory === cat.slug ? cat.color : undefined }}
          >
            {isAr ? cat.name_ar : cat.name_en}
          </Link>
        ))}
      </div>

      <h2 className="mb-4 text-xl font-bold">{t('findProvider')}</h2>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {providers.map((p) => (
          <div key={p.id} className="card group transition hover:-translate-y-0.5 hover:shadow-glow">
            <div className="flex items-start justify-between">
              <div className="flex items-center gap-3">
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-brand-100 text-lg font-bold text-brand-700 dark:bg-brand-900">
                  {providerDisplayName(p)[0] || '?'}
                </div>
                <div>
                  <h3 className="font-bold">{providerDisplayName(p)}</h3>
                  <p className="flex items-center gap-1 text-sm text-slate-500">
                    <MapPin className="h-3 w-3" /> {p.work_city || '—'}
                  </p>
                </div>
              </div>
              {p.is_available ? (
                <span className="rounded-full bg-emerald-100 px-2 py-0.5 text-xs font-medium text-emerald-700 dark:bg-emerald-900 dark:text-emerald-300">
                  {t('available')}
                </span>
              ) : (
                <span className="rounded-full bg-slate-100 px-2 py-0.5 text-xs text-slate-600">غير متاح</span>
              )}
            </div>
            <div className="mt-4 flex items-center justify-between">
              <span className="flex items-center gap-1 text-amber-500">
                <Star className="h-4 w-4 fill-current" /> {Number(p.average_rating) > 0 ? p.average_rating : '—'}
              </span>
              {p.kyc_status === 'pending' && (
                <span className="text-xs text-amber-600">قيد التوثيق</span>
              )}
            </div>

            {p.offered_services.length > 0 ? (
              <div className="mt-4 space-y-2 border-t border-slate-100 pt-4 dark:border-slate-800">
                <p className="text-xs font-semibold text-slate-500">خدمات هذا الحرفي:</p>
                {p.offered_services.map((svc) => {
                  const title = svc.display_title_ar || svc.name_ar
                  return (
                    <div key={svc.id} className="flex items-center justify-between gap-3 rounded-lg bg-slate-50 px-3 py-2.5 text-sm dark:bg-slate-800/50">
                      <div className="min-w-0 flex-1 text-end">
                        <p className="font-bold text-slate-800 dark:text-slate-100">{title}</p>
                        {(svc.price_subtitle || svc.description) && (
                          <p className="text-xs text-slate-500 mt-0.5">{svc.price_subtitle || svc.description}</p>
                        )}
                      </div>
                      <span className="shrink-0 text-base font-bold text-brand-600">
                        {Number(svc.price).toFixed(2)} ر.س
                      </span>
                    </div>
                  )
                })}
              </div>
            ) : (
              <p className="mt-4 text-xs text-slate-400">لا توجد خدمات منشورة</p>
            )}

            <div className="mt-4 flex gap-2">
              {p.offered_services.map((svc) => {
                const title = svc.display_title_ar || svc.name_ar
                const orderTo = `${orderBase}?provider=${p.id}&service=${svc.service_id}&price=${svc.price}&city=${encodeURIComponent(p.work_city || '')}&provider_name=${encodeURIComponent(providerDisplayName(p))}`
                return isAuth() ? (
                  <Link key={svc.id} to={orderTo} className="btn-primary flex-1 min-w-0 py-2 text-xs sm:text-sm">
                    <Zap className="h-4 w-4 shrink-0" /> طلب {title}
                  </Link>
                ) : (
                  <Link key={svc.id} to="/login" className="btn-primary flex-1 min-w-0 py-2 text-xs sm:text-sm">
                    طلب {title}
                  </Link>
                )
              })}
              {isAuth() && (
                <button
                  type="button"
                  disabled={favBusy === p.id}
                  onClick={() => addFavorite(p.id)}
                  className="btn-secondary shrink-0 px-3 py-2 text-sm"
                  title="إضافة للمفضلة"
                >
                  ♥
                </button>
              )}
            </div>
          </div>
        ))}
      </div>
      {loading && <p className="text-center text-slate-500 py-12">جاري التحميل...</p>}
      {!loading && !providers.length && (
        <p className="text-center text-slate-500 py-12">
          لا توجد خدمات منشورة{activeCategory ? ' في هذا التصنيف' : ''} — جرّب «الكل» أو مدينة أخرى
        </p>
      )}
    </div>
  )
}
