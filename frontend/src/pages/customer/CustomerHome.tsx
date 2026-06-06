import { Link } from 'react-router-dom'
import { useEffect, useState } from 'react'
import { Search, Star, Zap, Droplets, Paintbrush, Wrench, Hammer, Wind } from 'lucide-react'
import { api, type ServiceCategory } from '../../api/client'

const ICONS: Record<string, React.ElementType> = {
  painter: Paintbrush, plumber: Droplets, electrician: Zap,
  carpenter: Hammer, 'ac-technician': Wind,
}

export default function CustomerHome() {
  const [categories, setCategories] = useState<ServiceCategory[]>([])
  const [search, setSearch] = useState('')
  const [topProviders, setTopProviders] = useState<Array<{ id: number; name: string; rating: number; price: number }>>([])

  useEffect(() => {
    api.get('/services/categories/').then((r) => setCategories(r.data.results || r.data))
    api.get('/services/compare/', { params: { category: 'painter' } }).then((r) => {
      setTopProviders((r.data.providers || []).slice(0, 3))
    }).catch(() => {})
  }, [])

  const filtered = categories.filter((c) =>
    c.name_ar.includes(search) || c.name_en.toLowerCase().includes(search.toLowerCase())
  )

  return (
    <div className="mx-auto max-w-6xl space-y-8 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold lg:text-3xl">مرحباً بك في خدّامك 👋</h1>
        <p className="mt-1 text-slate-500">ابحث عن أفضل الحرفيين واحجز خدمتك بسهولة</p>
      </div>

      <div className="relative">
        <Search className="absolute start-4 top-1/2 h-5 w-5 -translate-y-1/2 text-slate-400" />
        <input
          className="input ps-12 text-lg"
          placeholder="🔍 ابحث عن خدمة..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
      </div>

      <section>
        <h2 className="mb-4 text-xl font-bold">📂 تصنيفات الخدمات</h2>
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 lg:grid-cols-4">
          {filtered.slice(0, 8).map((cat) => {
            const Icon = ICONS[cat.slug] || Wrench
            return (
              <Link
                key={cat.id}
                to={`/app/workers?category=${cat.slug}`}
                className="card group flex flex-col items-center gap-2 p-4 text-center transition hover:-translate-y-1 hover:shadow-glow"
              >
                <div
                  className="flex h-14 w-14 items-center justify-center rounded-2xl transition group-hover:scale-110"
                  style={{ backgroundColor: `${cat.color}20`, color: cat.color }}
                >
                  <Icon className="h-7 w-7" />
                </div>
                <span className="font-semibold">{cat.name_ar}</span>
              </Link>
            )
          })}
        </div>
      </section>

      <section>
        <div className="mb-4 flex items-center justify-between">
          <h2 className="text-xl font-bold">⭐ أفضل الحرفيين</h2>
          <Link to="/app/workers" className="text-sm font-medium text-brand-600">عرض الكل</Link>
        </div>
        <div className="grid gap-4 sm:grid-cols-3">
          {topProviders.map((p) => (
            <div key={p.id} className="card">
              <div className="flex items-center gap-3">
                <div className="flex h-12 w-12 items-center justify-center rounded-full bg-brand-100 text-lg font-bold text-brand-700">
                  {p.name[0]}
                </div>
                <div>
                  <p className="font-bold">{p.name}</p>
                  <p className="flex items-center gap-1 text-sm text-amber-500">
                    <Star className="h-4 w-4 fill-current" /> {p.rating}
                  </p>
                </div>
              </div>
              <p className="mt-3 text-lg font-bold text-brand-600">{p.price} ر.س</p>
              <Link
                to={`/app/orders/new?provider=${p.id}&price=${p.price}`}
                className="btn-primary mt-3 w-full py-2 text-sm"
              >
                احجز الآن
              </Link>
            </div>
          ))}
        </div>
      </section>

      <section className="rounded-2xl bg-gradient-to-l from-brand-600 to-emerald-600 p-6 text-white">
        <h2 className="text-xl font-bold">💸 عروض مميزة</h2>
        <p className="mt-2 opacity-90">خصم 15% على أول طلب دهان — استخدم كود KHADAMAK15</p>
        <Link to="/app/painting" className="mt-4 inline-block rounded-xl bg-white px-6 py-2 font-bold text-brand-700">
          اطلب دهان الآن 🎨
        </Link>
      </section>
    </div>
  )
}
