import { useEffect, useState } from 'react'
import { useTranslation } from 'react-i18next'
import { DollarSign, Briefcase, Star, Check } from 'lucide-react'
import { api, formatApiError, fetchCurrentUser, type Order } from '../api/client'
import { useAuthStore } from '../store/authStore'

export default function ProviderDashboard() {
  const { t } = useTranslation()
  const { user, setUser } = useAuthStore()
  const [pending, setPending] = useState<Order[]>([])
  const [earnings, setEarnings] = useState({
    total_earnings: 0, calculated_total: 0, pending_amount: 0, completed_payments: 0,
  })

  const loadEarnings = () => {
    api.get('/payments/earnings/').then((r) => setEarnings(r.data)).catch(() => {})
    fetchCurrentUser().then(setUser).catch(() => {})
  }

  const load = () => {
    api.get('/orders/nearby_pending/').then((r) => setPending(r.data)).catch(() => setPending([]))
    loadEarnings()
  }

  useEffect(() => {
    load()
    const onRefresh = () => loadEarnings()
    window.addEventListener('provider-earnings-refresh', onRefresh)
    return () => window.removeEventListener('provider-earnings-refresh', onRefresh)
  }, [setUser])

  const accept = async (id: number) => {
    try {
      await api.post(`/orders/${id}/accept/`)
      load()
    } catch (err) {
      alert(formatApiError(err, 'تعذر قبول الطلب'))
    }
  }

  const rating = user?.profile?.average_rating

  return (
    <div className="mx-auto max-w-7xl space-y-8">
      <h1 className="text-2xl font-bold lg:text-3xl">{t('dashboard')}</h1>

      <div className="grid gap-4 sm:grid-cols-3">
        {[
          {
            icon: DollarSign,
            label: 'الأرباح (مكتملة)',
            value: `${earnings.calculated_total ?? earnings.total_earnings} ر.س`,
            color: 'text-emerald-500',
          },
          { icon: Briefcase, label: 'طلبات جديدة', value: pending.length, color: 'text-brand-500' },
          { icon: Star, label: 'تقييمك', value: rating && Number(rating) > 0 ? rating : '—', color: 'text-amber-500' },
        ].map(({ icon: Icon, label, value, color }) => (
          <div key={label} className="card flex items-center gap-4">
            <Icon className={`h-10 w-10 ${color}`} />
            <div>
              <p className="text-sm text-slate-500">{label}</p>
              <p className="text-2xl font-bold">{value}</p>
            </div>
          </div>
        ))}
      </div>

      <section>
        <h2 className="mb-4 text-xl font-bold">طلبات جديدة في مدينتك</h2>
        <div className="space-y-4">
          {pending.map((order) => (
            <div key={order.id} className="card flex flex-wrap items-center justify-between gap-4 border-s-4 border-brand-500">
              <div>
                <span className="font-mono text-sm text-brand-600">{order.order_number}</span>
                <h3 className="font-bold">{order.title}</h3>
                <p className="text-sm text-slate-500">{order.city} • {order.estimated_price} ر.س</p>
              </div>
              <button type="button" onClick={() => accept(order.id)} className="btn-primary py-2">
                <Check className="h-4 w-4" /> قبول
              </button>
            </div>
          ))}
          {!pending.length && <p className="text-slate-500">لا توجد طلبات مفتوحة في مدينتك حالياً</p>}
        </div>
      </section>
    </div>
  )
}
