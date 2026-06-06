import { useEffect, useState } from 'react'
import { Plus, Power } from 'lucide-react'
import { api, formatApiError } from '../../api/client'

interface Service {
  id: number
  name_ar: string
  category: number
  base_price: string
  is_active: boolean
}

interface Category {
  id: number
  name_ar: string
  slug: string
  is_active: boolean
}

interface ProviderOffering {
  id: number
  service_name: string
  provider_name: string
  price: string
  is_active: boolean
}

export default function AdminServices() {
  const [services, setServices] = useState<Service[]>([])
  const [categories, setCategories] = useState<Category[]>([])
  const [offerings, setOfferings] = useState<ProviderOffering[]>([])
  const [form, setForm] = useState({ name_ar: '', name_en: '', category: '', base_price: '0' })
  const [error, setError] = useState('')

  const load = () => {
    api.get('/services/admin/services/').then((r) => setServices(r.data.results || r.data))
    api.get('/services/admin/categories/').then((r) => setCategories(r.data.results || r.data))
    api.get('/services/admin/provider-services/').then((r) => setOfferings(r.data.results || r.data))
  }

  useEffect(() => { load() }, [])

  const addService = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await api.post('/services/admin/services/', {
        name_ar: form.name_ar,
        name_en: form.name_en || form.name_ar,
        category: Number(form.category),
        base_price: form.base_price,
        is_active: true,
      })
      setForm({ name_ar: '', name_en: '', category: '', base_price: '0' })
      load()
    } catch (err) {
      setError(formatApiError(err, 'فشل الإضافة'))
    }
  }

  const toggleService = async (s: Service) => {
    await api.patch(`/services/admin/services/${s.id}/`, { is_active: !s.is_active })
    load()
  }

  const toggleCategory = async (c: Category) => {
    await api.patch(`/services/admin/categories/${c.id}/`, { is_active: !c.is_active })
    load()
  }

  const toggleOffering = async (o: ProviderOffering) => {
    await api.patch(`/services/admin/provider-services/${o.id}/`, { is_active: !o.is_active })
    load()
  }

  return (
    <div className="space-y-8">
      <h1 className="text-2xl font-bold">إدارة الخدمات</h1>
      <section>
        <h2 className="font-bold mb-3">التصنيفات</h2>
        <div className="flex flex-wrap gap-2">
          {categories.map((c) => (
            <button key={c.id} type="button" onClick={() => toggleCategory(c)}
              className={`rounded-full px-3 py-1 text-sm flex items-center gap-1 ${c.is_active ? 'bg-emerald-100 text-emerald-800' : 'bg-slate-200 text-slate-600'}`}>
              <Power className="h-3 w-3" /> {c.name_ar}
            </button>
          ))}
        </div>
      </section>
      <section>
        <h2 className="font-bold mb-3">إضافة خدمة للكتالوج</h2>
        <form onSubmit={addService} className="card grid gap-3 sm:grid-cols-4">
          <input className="input" placeholder="الاسم عربي" value={form.name_ar}
            onChange={(e) => setForm({ ...form, name_ar: e.target.value })} required />
          <select className="input" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} required>
            <option value="">التصنيف</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name_ar}</option>)}
          </select>
          <input className="input" type="number" placeholder="السعر الأساسي" value={form.base_price}
            onChange={(e) => setForm({ ...form, base_price: e.target.value })} />
          <button type="submit" className="btn-primary"><Plus className="h-5 w-5" /> إضافة</button>
        </form>
        {error && <p className="text-sm text-red-500 mt-2">{error}</p>}
      </section>
      <section className="space-y-2">
        <h2 className="font-bold">كتالوج الخدمات</h2>
        {services.map((s) => (
          <div key={s.id} className="card flex justify-between items-center">
            <span>{s.name_ar} — {s.base_price} ر.س</span>
            <button type="button" onClick={() => toggleService(s)}
              className={`text-sm px-3 py-1 rounded-lg ${s.is_active ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'}`}>
              {s.is_active ? 'مفعّلة' : 'موقوفة'}
            </button>
          </div>
        ))}
      </section>
      <section className="space-y-2">
        <h2 className="font-bold">عروض الحرفيين (إيقاف مؤقت)</h2>
        {offerings.slice(0, 30).map((o) => (
          <div key={o.id} className="card flex justify-between items-center text-sm">
            <span>{o.provider_name} — {o.service_name} ({o.price} ر.س)</span>
            <button type="button" onClick={() => toggleOffering(o)}
              className={`px-3 py-1 rounded-lg ${o.is_active ? 'bg-emerald-100' : 'bg-red-100'}`}>
              {o.is_active ? 'نشط' : 'موقوف' }
            </button>
          </div>
        ))}
      </section>
    </div>
  )
}
