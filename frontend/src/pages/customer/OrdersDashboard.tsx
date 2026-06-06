import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Clock, CheckCircle, AlertCircle, Loader2, Plus, Star } from 'lucide-react'
import { api, formatApiError, type Order } from '../../api/client'

const STATUS: Record<string, { label: string; color: string; icon: React.ElementType }> = {
  pending: { label: 'قيد الانتظار', color: 'bg-amber-100 text-amber-800', icon: Clock },
  accepted: { label: 'مقبول', color: 'bg-blue-100 text-blue-800', icon: Loader2 },
  in_progress: { label: 'قيد التنفيذ', color: 'bg-violet-100 text-violet-800', icon: Loader2 },
  not_completed: { label: 'لم يكتمل', color: 'bg-orange-100 text-orange-800', icon: AlertCircle },
  completed: { label: 'مكتمل', color: 'bg-emerald-100 text-emerald-800', icon: CheckCircle },
  cancelled: { label: 'ملغي', color: 'bg-red-100 text-red-800', icon: AlertCircle },
}

export default function OrdersDashboard() {
  const [orders, setOrders] = useState<Order[]>([])
  const [expanded, setExpanded] = useState<number | null>(null)
  const [rating, setRating] = useState({ score: 5, comment: '' })
  const [busy, setBusy] = useState<number | null>(null)

  const load = () => {
    api.get('/orders/').then((r) => setOrders(r.data.results || r.data)).catch(() => {})
  }

  useEffect(() => { load() }, [])

  const cancelOrder = async (id: number) => {
    if (!confirm('إلغاء هذا الطلب؟')) return
    setBusy(id)
    try {
      await api.post(`/orders/${id}/update_status/`, { status: 'cancelled', reason: 'طلب العميل' })
      load()
    } catch (err) {
      alert(formatApiError(err))
    } finally {
      setBusy(null)
    }
  }

  const submitRating = async (id: number) => {
    setBusy(id)
    try {
      await api.post(`/orders/${id}/rate/`, rating)
      setExpanded(null)
      load()
    } catch (err) {
      alert(formatApiError(err))
    } finally {
      setBusy(null)
    }
  }

  const stats = {
    active: orders.filter((o) => ['pending', 'accepted', 'in_progress', 'not_completed'].includes(o.status)).length,
    completed: orders.filter((o) => o.status === 'completed').length,
    cancelled: orders.filter((o) => o.status === 'cancelled').length,
  }

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold">📦 طلباتي</h1>
          <p className="text-slate-500">تتبع حالة جميع طلباتك</p>
        </div>
        <Link to="/app/orders/new" className="btn-primary py-2">
          <Plus className="h-5 w-5" /> طلب جديد (اختر حرفي)
        </Link>
      </div>

      <div className="grid grid-cols-3 gap-4">
        <div className="card text-center">
          <p className="text-2xl font-bold text-violet-600">{stats.active}</p>
          <p className="text-sm text-slate-500">🟡 قيد التنفيذ</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold text-emerald-600">{stats.completed}</p>
          <p className="text-sm text-slate-500">🟢 مكتمل</p>
        </div>
        <div className="card text-center">
          <p className="text-2xl font-bold text-red-600">{stats.cancelled}</p>
          <p className="text-sm text-slate-500">🔴 ملغي</p>
        </div>
      </div>

      <div className="space-y-4">
        {orders.map((order) => {
          const st = STATUS[order.status] || STATUS.pending
          const Icon = st.icon
          const isOpen = expanded === order.id
          return (
            <div key={order.id} className="card">
              <div className="flex flex-wrap items-start justify-between gap-4">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono text-sm text-brand-600">{order.order_number}</span>
                    <span className={`rounded-full px-2 py-0.5 text-xs font-medium ${st.color}`}>
                      <Icon className="inline h-3 w-3 me-1" />
                      {order.status_display || st.label}
                    </span>
                  </div>
                  <h3 className="mt-1 text-lg font-bold">{order.title}</h3>
                  <p className="text-sm text-slate-500">
                    {order.service_detail?.name_ar}
                    {order.provider_detail && (
                      <> • الحرفي: {order.provider_detail.user.first_name} {order.provider_detail.user.last_name}</>
                    )}
                    {!order.provider_detail && order.status === 'pending' && (
                      <> • بانتظار تعيين حرفي</>
                    )}
                  </p>
                </div>
                <div className="text-end space-y-2">
                  <p className="text-xl font-bold text-brand-600">
                    {order.final_price || order.estimated_price} ر.س
                  </p>
                  {order.can_rate && (
                    <button
                      type="button"
                      onClick={() => setExpanded(order.id)}
                      className="btn-primary py-1.5 text-xs w-full"
                    >
                      <Star className="h-3 w-3" /> قيّم الحرفي
                    </button>
                  )}
                  {order.is_rated && (
                    <p className="text-xs text-emerald-600 font-medium">✓ تم التقييم</p>
                  )}
                  <button
                    type="button"
                    onClick={() => setExpanded(isOpen ? null : order.id)}
                    className="btn-secondary py-1.5 text-xs w-full"
                  >
                    {isOpen ? 'إخفاء' : 'تفاصيل'}
                  </button>
                </div>
              </div>
              {isOpen && (
                <div className="mt-4 border-t border-slate-200 pt-4 dark:border-slate-700 space-y-3">
                  {order.description && <p className="text-sm">{order.description}</p>}
                  <p className="text-sm text-slate-500">{order.address} — {order.city}</p>
                  <p className="text-sm">الموعد: {new Date(order.scheduled_at).toLocaleString('ar')}</p>
                  {['pending', 'accepted'].includes(order.status) && (
                    <button
                      type="button"
                      disabled={busy === order.id}
                      onClick={() => cancelOrder(order.id)}
                      className="text-sm text-red-600 font-medium"
                    >
                      إلغاء الطلب
                    </button>
                  )}
                  {order.status === 'completed' && order.can_rate && (
                    <div className="rounded-xl bg-amber-50 border border-amber-200 p-4 dark:bg-amber-950/30">
                      <p className="mb-2 text-sm font-bold flex items-center gap-1">
                        <Star className="h-4 w-4 text-amber-500" /> تقييم الحرفي
                      </p>
                      {order.provider_detail && (
                        <p className="text-xs text-slate-600 mb-2">
                          كيف كانت تجربتك مع {order.provider_detail.user.first_name} {order.provider_detail.user.last_name}؟
                        </p>
                      )}
                      <select
                        className="input mb-2"
                        value={rating.score}
                        onChange={(e) => setRating({ ...rating, score: Number(e.target.value) })}
                      >
                        {[5, 4, 3, 2, 1].map((n) => (
                          <option key={n} value={n}>{n} نجوم</option>
                        ))}
                      </select>
                      <textarea
                        className="input mb-2 min-h-[60px]"
                        placeholder="تعليق (اختياري)"
                        value={rating.comment}
                        onChange={(e) => setRating({ ...rating, comment: e.target.value })}
                      />
                      <button
                        type="button"
                        disabled={busy === order.id}
                        onClick={() => submitRating(order.id)}
                        className="btn-primary py-2 text-sm"
                      >
                        إرسال التقييم
                      </button>
                    </div>
                  )}
                  {order.status === 'completed' && order.is_rated && (
                    <p className="text-sm text-emerald-600 font-medium flex items-center gap-1">
                      <CheckCircle className="h-4 w-4" /> شكراً — تم إرسال تقييمك
                    </p>
                  )}
                  {order.status === 'accepted' && (
                    <Link to="/app/chat" className="text-sm text-brand-600 font-medium">فتح المحادثة</Link>
                  )}
                </div>
              )}
            </div>
          )
        })}
        {!orders.length && (
          <div className="card py-16 text-center">
            <p className="text-slate-500">لا توجد طلبات</p>
            <Link to="/app/orders/new" className="btn-primary mt-4 inline-flex">إنشاء طلب</Link>
          </div>
        )}
      </div>
    </div>
  )
}
