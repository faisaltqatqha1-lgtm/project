import { useEffect, useState } from 'react'
import { Plus, Trash2, Eye } from 'lucide-react'
import { api } from '../../api/client'
import { useAuthStore } from '../../store/authStore'

interface ProviderService {
  id: number
  service: { name_ar: string }
  offer_title_ar: string
  price_subtitle: string
  price: string
  description: string
  display_title_ar: string
  is_active: boolean
}

interface DeletionReq {
  id: number
  service_name: string
  status: string
  reason: string
}

function CustomerPreview({
  title,
  priceSubtitle,
  price,
}: {
  title: string
  priceSubtitle: string
  price: string
}) {
  const user = useAuthStore((s) => s.user)
  const name = user ? `${user.first_name || ''} ${user.last_name || ''}`.trim() : 'اسمك'

  return (
    <div className="rounded-xl border border-dashed border-brand-300 bg-slate-50 p-4 dark:bg-slate-900/50">
      <p className="mb-2 flex items-center gap-1 text-xs font-semibold text-brand-600">
        <Eye className="h-4 w-4" /> معاينة كما يراها العميل
      </p>
      <div className="rounded-lg bg-white p-3 shadow-sm dark:bg-slate-800">
        <p className="text-xs text-slate-500 mb-2">خدمات هذا الحرفي:</p>
        <div className="flex items-center justify-between gap-2 rounded-lg bg-slate-50 px-3 py-2 text-sm dark:bg-slate-700/50">
          <div className="min-w-0 text-end">
            <p className="font-bold text-slate-800 dark:text-slate-100">{title || 'عنوان الخدمة'}</p>
            <p className="text-xs text-slate-500">{priceSubtitle || 'سعر يبدأ من ... ر.س/ساعة'}</p>
          </div>
          <span className="shrink-0 text-lg font-bold text-brand-600">
            {price ? `${Number(price).toFixed(2)}` : '0.00'} ر.س
          </span>
        </div>
        <button type="button" className="btn-primary mt-3 w-full py-2 text-sm pointer-events-none">
          طلب {title || 'الخدمة'}
        </button>
      </div>
      <p className="mt-2 text-[10px] text-slate-400">بطاقة {name || 'الحرفي'} — مقتطع من صفحة الحرفيين</p>
    </div>
  )
}

export default function ProviderPricing() {
  const [services, setServices] = useState<ProviderService[]>([])
  const [allServices, setAllServices] = useState<{ id: number; name_ar: string }[]>([])
  const [hourlyRate, setHourlyRate] = useState('')
  const [form, setForm] = useState({
    service_id: '',
    offer_title_ar: '',
    price_subtitle: '',
    price: '',
    description: '',
  })
  const [deletions, setDeletions] = useState<DeletionReq[]>([])
  const [msg, setMsg] = useState('')
  const [error, setError] = useState('')

  const load = () => {
    api.get('/services/provider/services/').then((r) => setServices(r.data.results || r.data))
    api.get('/services/items/').then((r) => setAllServices(r.data.results || r.data))
    api.get('/services/provider/services/deletion_requests/').then((r) => setDeletions(r.data))
    api.get('/auth/me/').then((r) => {
      const rate = r.data.profile?.hourly_rate
      if (rate) setHourlyRate(String(rate))
    }).catch(() => {})
  }

  useEffect(() => { load() }, [])

  const onCatalogChange = (serviceId: string) => {
    const cat = allServices.find((s) => String(s.id) === serviceId)
    setForm((f) => ({
      ...f,
      service_id: serviceId,
      offer_title_ar: f.offer_title_ar || (cat ? `خدمة ${cat.name_ar}` : ''),
      price_subtitle: f.price_subtitle || (hourlyRate ? `سعر يبدأ من ${hourlyRate} ر.س/ساعة` : ''),
    }))
  }

  const previewTitle = form.offer_title_ar
    || allServices.find((s) => String(s.id) === form.service_id)?.name_ar
    || ''

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setMsg('')
    try {
      await api.post('/services/provider/services/', {
        service_id: Number(form.service_id),
        offer_title_ar: form.offer_title_ar.trim(),
        price_subtitle: form.price_subtitle.trim(),
        price: form.price,
        description: form.description.trim(),
      })
      setForm({ service_id: '', offer_title_ar: '', price_subtitle: '', price: '', description: '' })
      setMsg('تمت إضافة الخدمة — ستظهر للعملاء فوراً بعد التوثيق')
      load()
    } catch (err: unknown) {
      const data = (err as { response?: { data?: Record<string, string[] | string> } })?.response?.data
      const first = data && typeof data === 'object'
        ? Object.values(data).flat().join(' ')
        : 'تعذّر الحفظ'
      setError(first || 'تعذّر الحفظ')
    }
  }

  const requestDeletion = async (id: number) => {
    const reason = window.prompt('سبب طلب الحذف (اختياري):') || ''
    setMsg('')
    try {
      await api.post(`/services/provider/services/${id}/request_deletion/`, { reason })
      setMsg('تم إرسال طلب الحذف للمدير')
      load()
    } catch {
      setMsg('تعذّر إرسال الطلب — قد يكون هناك طلب معلّق مسبقاً')
    }
  }

  return (
    <div className="mx-auto max-w-4xl space-y-6">
      <h1 className="text-2xl font-bold">💰 إضافة خدمة للعملاء</h1>
      <p className="text-slate-500">
        املأ البيانات كما تريد أن تظهر في بطاقة الحرفي: العنوان، وصف السعر، والسعر الإجمالي.
      </p>
      {msg && <p className="text-sm text-brand-600">{msg}</p>}
      {error && <p className="text-sm text-red-500">{error}</p>}

      <form onSubmit={submit} className="card space-y-4">
        <div className="grid gap-4 lg:grid-cols-2">
          <div className="space-y-4">
            <div>
              <label className="mb-1 block text-sm font-medium">نوع الخدمة (من الكتالوج) *</label>
              <select
                className="input"
                value={form.service_id}
                onChange={(e) => onCatalogChange(e.target.value)}
                required
              >
                <option value="">اختر الخدمة...</option>
                {allServices.map((s) => (
                  <option key={s.id} value={s.id}>{s.name_ar}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">عنوان العرض للعميل *</label>
              <input
                className="input"
                placeholder="مثال: خدمة كهربائي"
                value={form.offer_title_ar}
                onChange={(e) => setForm({ ...form, offer_title_ar: e.target.value })}
                required
              />
              <p className="mt-1 text-xs text-slate-500">يظهر بخط عريض في بطاقة الخدمة</p>
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">وصف السعر (سطر ثانوي) *</label>
              <input
                className="input"
                placeholder={hourlyRate ? `سعر يبدأ من ${hourlyRate} ر.س/ساعة` : 'سعر يبدأ من 80 ر.س/ساعة'}
                value={form.price_subtitle}
                onChange={(e) => setForm({ ...form, price_subtitle: e.target.value })}
                required
              />
              <p className="mt-1 text-xs text-slate-500">مثال: سعر يبدأ من 80 ر.س/ساعة</p>
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">السعر المعروض (ر.س) *</label>
              <input
                className="input"
                type="number"
                min="0"
                step="0.01"
                placeholder="160.00"
                value={form.price}
                onChange={(e) => setForm({ ...form, price: e.target.value })}
                required
              />
              <p className="mt-1 text-xs text-slate-500">الرقم الأزرق الكبير الذي يراه العميل (مثل 160.00 ر.س)</p>
            </div>
            <div>
              <label className="mb-1 block text-sm font-medium">ملاحظات إضافية (اختياري)</label>
              <textarea
                className="input min-h-[80px]"
                placeholder="تفاصيل إضافية لا تظهر في البطاقة المختصرة"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
            </div>
            <button type="submit" className="btn-primary w-full">
              <Plus className="h-5 w-5" /> نشر الخدمة للعملاء
            </button>
          </div>
          <CustomerPreview
            title={previewTitle}
            priceSubtitle={form.price_subtitle}
            price={form.price}
          />
        </div>
      </form>

      <div className="space-y-3">
        <h2 className="font-bold">خدماتك المنشورة</h2>
        {services.map((s) => (
          <div key={s.id} className="card">
            <div className="flex items-center justify-between gap-2 rounded-lg bg-slate-50 px-3 py-2 dark:bg-slate-800/50">
              <div>
                <p className="font-bold">{s.display_title_ar || s.service.name_ar}</p>
                <p className="text-xs text-slate-500">{s.price_subtitle}</p>
              </div>
              <p className="text-xl font-bold text-brand-600">{Number(s.price).toFixed(2)} ر.س</p>
            </div>
            <div className="mt-3 flex justify-end">
              <button
                type="button"
                className="text-sm text-red-600 flex items-center gap-1"
                onClick={() => requestDeletion(s.id)}
              >
                <Trash2 className="h-4 w-4" /> طلب حذف
              </button>
            </div>
          </div>
        ))}
        {!services.length && <p className="text-center text-slate-500 py-8">لم تُضف خدمات بعد</p>}
      </div>

      {deletions.length > 0 && (
        <div className="space-y-2">
          <h2 className="font-bold">طلبات الحذف</h2>
          {deletions.map((d) => (
            <div key={d.id} className="card text-sm">
              {d.service_name} — {d.status === 'pending' ? 'قيد المراجعة' : d.status}
              {d.reason && <span className="text-slate-500"> ({d.reason})</span>}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
