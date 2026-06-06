import { useEffect, useState, useMemo } from 'react'
import { useNavigate, useSearchParams, Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { User, MapPin, Star } from 'lucide-react'
import { api, formatApiError } from '../api/client'

interface ProviderOffering {
  service_id: number
  name_ar: string
  display_title_ar?: string
  price_subtitle?: string
  price: string
  description?: string
}

interface ProviderDetail {
  id: number
  user: { first_name: string; last_name: string; username?: string }
  provider_name?: string
  work_city: string
  average_rating: string
  offered_services: ProviderOffering[]
}

interface MarketplaceItem {
  provider_id: number
  provider_name: string
  work_city: string
  average_rating: string
  service_id: number
  name_ar: string
  display_title_ar?: string
  price: string
  price_subtitle?: string
}

export default function CreateOrder() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [params] = useSearchParams()
  const initialProvider = params.get('provider') || ''
  const initialService = params.get('service') || ''

  const [selectedProviderId, setSelectedProviderId] = useState(initialProvider)
  const [provider, setProvider] = useState<ProviderDetail | null>(null)
  const [marketplace, setMarketplace] = useState<MarketplaceItem[]>([])
  const [loadingMarket, setLoadingMarket] = useState(true)
  const [loadingProvider, setLoadingProvider] = useState(false)
  const [form, setForm] = useState({
    service: initialService,
    title: '',
    description: '',
    address: '',
    city: params.get('city') || '',
    scheduled_at: '',
    estimated_price: params.get('price') || '',
    promo_code_str: '',
    is_urgent: false,
    paint_type: params.get('paint_type') || '',
    paint_quality: params.get('paint_quality') || '',
    area_sqm: params.get('area_sqm') || params.get('area') || '',
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [promoOk, setPromoOk] = useState('')

  useEffect(() => {
    setLoadingMarket(true)
    api.get('/services/marketplace/')
      .then((r) => setMarketplace(r.data.results || r.data || []))
      .catch(() => setMarketplace([]))
      .finally(() => setLoadingMarket(false))
  }, [])

  const providerOptions = useMemo(() => {
    const map = new Map<number, { id: number; name: string; city: string; rating: string; servicesCount: number }>()
    for (const item of marketplace) {
      if (!map.has(item.provider_id)) {
        map.set(item.provider_id, {
          id: item.provider_id,
          name: item.provider_name,
          city: item.work_city,
          rating: item.average_rating,
          servicesCount: 0,
        })
      }
      map.get(item.provider_id)!.servicesCount += 1
    }
    return Array.from(map.values()).sort((a, b) => Number(b.rating) - Number(a.rating))
  }, [marketplace])

  useEffect(() => {
    if (!selectedProviderId) {
      setProvider(null)
      return
    }
    setLoadingProvider(true)
    setError('')
    api.get(`/auth/providers/${selectedProviderId}/`)
      .then((r) => {
        setProvider(r.data)
        if (!form.city && r.data.work_city) {
          setForm((f) => ({ ...f, city: r.data.work_city }))
        }
      })
      .catch(() => {
        setProvider(null)
        setError('تعذر تحميل بيانات الحرفي')
      })
      .finally(() => setLoadingProvider(false))
    // نُعيد الجلب عند تغيير الحرفي فقط — دون إعادة تشغيل عند كل تحديث للنموذج
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedProviderId])

  const providerOfferings = provider?.offered_services || []
  const providerFullName = provider
    ? (provider.provider_name || `${provider.user.first_name} ${provider.user.last_name}`.trim() || provider.user.username || '')
    : providerOptions.find((p) => String(p.id) === selectedProviderId)?.name || ''

  const onProviderChange = (id: string) => {
    setSelectedProviderId(id)
    setForm((f) => ({ ...f, service: '', estimated_price: '', title: '' }))
  }

  const onServiceChange = (serviceId: string) => {
    const offering = providerOfferings.find((o) => String(o.service_id) === serviceId)
    setForm((f) => ({
      ...f,
      service: serviceId,
      estimated_price: offering ? offering.price : f.estimated_price,
      title: f.title || (offering ? `طلب ${offering.display_title_ar || offering.name_ar}` : f.title),
    }))
  }

  useEffect(() => {
    if (initialService && providerOfferings.length) {
      onServiceChange(initialService)
    }
    // تعبئة الخدمة من الرابط عند جاهزية عروض الحرفي
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [provider?.id, initialService])

  const validatePromo = async () => {
    if (!form.promo_code_str.trim()) return
    try {
      const { data } = await api.post('/services/promo/validate/', {
        code: form.promo_code_str.trim(),
        amount: Number(form.estimated_price) || 0,
      })
      setPromoOk(data.valid ? `خصم ${data.discount} ر.س` : '')
      setError('')
    } catch (err) {
      setPromoOk('')
      setError(formatApiError(err, 'كود غير صالح'))
    }
  }

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!selectedProviderId) {
      setError('اختر الحرفي أولاً')
      return
    }
    if (!form.service) {
      setError('اختر الخدمة من قائمة الحرفي')
      return
    }
    if (!providerOfferings.some((o) => String(o.service_id) === form.service)) {
      setError('الخدمة المختارة غير متوفرة لدى هذا الحرفي')
      return
    }
    setLoading(true)
    setError('')
    try {
      const payload: Record<string, unknown> = {
        title: form.title,
        description: form.description,
        address: form.address,
        city: form.city,
        scheduled_at: new Date(form.scheduled_at).toISOString(),
        is_urgent: form.is_urgent,
        service: Number(form.service),
        provider: Number(selectedProviderId),
        estimated_price: Number(form.estimated_price) || 0,
      }
      if (form.area_sqm) payload.area_sqm = parseFloat(form.area_sqm)
      if (form.paint_type) {
        payload.paint_type = form.paint_type
        payload.paint_quality = form.paint_quality
      }
      if (form.promo_code_str.trim()) payload.promo_code_str = form.promo_code_str.trim().toUpperCase()
      await api.post('/orders/', payload)
      navigate('/app/orders')
    } catch (err) {
      setError(formatApiError(err, 'تأكد من إكمال الحقول'))
    } finally {
      setLoading(false)
    }
  }

  if (loadingMarket) {
    return <p className="text-slate-500 py-12 text-center">جاري تحميل الحرفيين...</p>
  }

  if (!loadingMarket && !providerOptions.length) {
    return (
      <div className="mx-auto max-w-lg text-center space-y-4 py-12">
        <p className="text-slate-600">لا يوجد حرفيون أضافوا خدمات بعد.</p>
        <Link to="/app/workers" className="btn-primary inline-flex">تصفح لاحقاً</Link>
      </div>
    )
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-2xl font-bold">{t('createOrder')}</h1>
      <p className="text-slate-500 text-sm">اختر الحرفي ثم خدمته — سيصل الطلب مباشرة إلى لوحة الحرفي</p>

      <form onSubmit={submit} className="card space-y-4">
        <div>
          <label className="mb-1 block text-sm font-medium">اختر الحرفي *</label>
          <select
            className="input"
            value={selectedProviderId}
            onChange={(e) => onProviderChange(e.target.value)}
            required
          >
            <option value="">— اختر حرفياً —</option>
            {providerOptions.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name} — {p.city || 'بدون مدينة'} ({p.servicesCount} خدمة)
                {Number(p.rating) > 0 ? ` ⭐ ${p.rating}` : ''}
              </option>
            ))}
          </select>
          <Link to="/app/workers" className="mt-2 inline-block text-xs text-brand-600 font-medium">
            تصفح جميع الحرفيين والخدمات →
          </Link>
        </div>

        {selectedProviderId && loadingProvider && (
          <p className="text-sm text-slate-500">جاري تحميل خدمات الحرفي...</p>
        )}

        {selectedProviderId && provider && (
          <div className="rounded-xl border border-brand-200 bg-brand-50/50 p-4 dark:border-brand-800 dark:bg-brand-950/30">
            <div className="flex items-center gap-3">
              <div className="flex h-11 w-11 items-center justify-center rounded-full bg-brand-600 text-white font-bold">
                {providerFullName[0] || '?'}
              </div>
              <div>
                <p className="font-bold flex items-center gap-1">
                  <User className="h-4 w-4" /> {providerFullName}
                </p>
                <p className="text-xs text-slate-500 flex items-center gap-1">
                  <MapPin className="h-3 w-3" /> {provider.work_city || '—'}
                  {Number(provider.average_rating) > 0 && (
                    <span className="flex items-center gap-0.5 text-amber-600 ms-2">
                      <Star className="h-3 w-3 fill-current" /> {provider.average_rating}
                    </span>
                  )}
                </p>
              </div>
            </div>
            <p className="mt-2 text-xs text-brand-700 dark:text-brand-300">
              بعد الإرسال يظهر الطلب في «طلباتي» عند هذا الحرفي فوراً
            </p>
          </div>
        )}

        <div>
          <label className="mb-1 block text-sm font-medium">اسم الحرفي</label>
          <input
            className="input bg-slate-50 dark:bg-slate-800"
            value={providerFullName}
            readOnly
            placeholder="يُعبأ تلقائياً بعد اختيار الحرفي"
            required={!!selectedProviderId}
          />
        </div>

        <div>
          <label className="mb-1 block text-sm font-medium">الخدمة *</label>
          <select
            className="input"
            value={form.service}
            onChange={(e) => onServiceChange(e.target.value)}
            required
            disabled={!selectedProviderId || !providerOfferings.length}
          >
            <option value="">
              {!selectedProviderId ? 'اختر الحرفي أولاً' : 'اختر خدمة...'}
            </option>
            {providerOfferings.map((o) => (
              <option key={o.service_id} value={o.service_id}>
                {o.display_title_ar || o.name_ar}
                {o.price_subtitle ? ` (${o.price_subtitle})` : ''}
                {` — ${o.price} ر.س`}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="mb-1 block text-sm font-medium">عنوان الطلب</label>
          <input className="input" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} required />
        </div>
        <div>
          <label className="mb-1 block text-sm font-medium">الوصف</label>
          <textarea className="input min-h-[100px]" value={form.description} onChange={(e) => setForm({ ...form, description: e.target.value })} required />
        </div>
        {form.paint_type && (
          <div className="rounded-xl bg-brand-50 p-3 text-sm dark:bg-brand-950">
            🎨 دهان: {form.paint_type} — {form.paint_quality}
            {form.area_sqm && <> — {form.area_sqm} م²</>}
          </div>
        )}
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-sm">العنوان</label>
            <input className="input" value={form.address} onChange={(e) => setForm({ ...form, address: e.target.value })} required />
          </div>
          <div>
            <label className="mb-1 block text-sm">المدينة</label>
            <input className="input" value={form.city} onChange={(e) => setForm({ ...form, city: e.target.value })} required />
          </div>
        </div>
        <div className="grid gap-4 sm:grid-cols-2">
          <div>
            <label className="mb-1 block text-sm">الموعد</label>
            <input type="datetime-local" className="input" value={form.scheduled_at}
              onChange={(e) => setForm({ ...form, scheduled_at: e.target.value })} required />
          </div>
          <div>
            <label className="mb-1 block text-sm">السعر التقديري (ر.س)</label>
            <input type="number" min="0" className="input" value={form.estimated_price}
              onChange={(e) => setForm({ ...form, estimated_price: e.target.value })} required />
          </div>
        </div>
        <div>
          <label className="mb-1 block text-sm">كود الخصم (اختياري)</label>
          <div className="flex gap-2">
            <input className="input" placeholder="مثال: KHADAMAK15" value={form.promo_code_str}
              onChange={(e) => { setForm({ ...form, promo_code_str: e.target.value }); setPromoOk('') }} />
            <button type="button" onClick={validatePromo} className="btn-secondary whitespace-nowrap">تحقق</button>
          </div>
          {promoOk && <p className="mt-1 text-sm text-emerald-600">{promoOk}</p>}
        </div>
        <label className="flex items-center gap-2 cursor-pointer">
          <input type="checkbox" checked={form.is_urgent} onChange={(e) => setForm({ ...form, is_urgent: e.target.checked })} className="rounded" />
          <span className="text-sm font-medium text-red-600">طلب عاجل ⚡</span>
        </label>
        {error && <p className="text-sm text-red-500">{error}</p>}
        <button type="submit" disabled={loading || !selectedProviderId || !form.service} className="btn-primary w-full">
          {loading ? '...' : 'إرسال الطلب للحرفي'}
        </button>
      </form>
    </div>
  )
}
