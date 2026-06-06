import { useEffect, useState } from 'react'
import { Check, Play, Flag, RotateCcw, XCircle } from 'lucide-react'
import { api, formatApiError, type Order } from '../../api/client'

export default function ProviderOrders() {
  const [orders, setOrders] = useState<Order[]>([])
  const [busy, setBusy] = useState<number | null>(null)

  const load = () => {
    api.get('/orders/').then((r) => setOrders(r.data.results || r.data)).catch(() => {})
  }

  useEffect(() => { load() }, [])

  const updateStatus = async (id: number, status: string, final_price?: string) => {
    if (status.startsWith('revert_')) {
      const target = status.replace('revert_', '')
      if (!confirm(`إرجاع الطلب إلى «${target === 'in_progress' ? 'قيد التنفيذ' : target === 'accepted' ? 'مقبول' : 'لم يكتمل'}»؟ سيتم خصم المبلغ من أرباحك إن كان مكتملاً.`)) {
        return
      }
      status = target
    }
    if (status === 'not_completed' && !confirm('تعيين الطلب كـ «لم يكتمل»؟')) return
    setBusy(id)
    try {
      const body: Record<string, unknown> = { status }
      if (final_price) body.final_price = final_price
      await api.post(`/orders/${id}/update_status/`, body)
      load()
      window.dispatchEvent(new Event('provider-earnings-refresh'))
    } catch (err) {
      alert(formatApiError(err))
    } finally {
      setBusy(null)
    }
  }

  return (
    <div className="mx-auto max-w-6xl space-y-6">
      <h1 className="text-2xl font-bold">📦 طلباتي</h1>
      <div className="space-y-4">
        {orders.map((order) => (
          <div key={order.id} className="card flex flex-wrap items-center justify-between gap-4">
            <div>
              <span className="font-mono text-sm text-brand-600">{order.order_number}</span>
              <h3 className="font-bold">{order.title}</h3>
              <p className="text-sm text-slate-500">{order.city} • {order.estimated_price} ر.س</p>
              <p className={`text-sm font-medium ${
                order.status === 'completed' ? 'text-emerald-600' :
                order.status === 'not_completed' ? 'text-orange-600' :
                'text-brand-600'
              }`}>
                {order.status_display}
              </p>
            </div>
            <div className="flex flex-wrap gap-2">
              {order.status === 'accepted' && (
                <>
                  <button type="button" disabled={busy === order.id}
                    onClick={() => updateStatus(order.id, 'in_progress')}
                    className="btn-secondary py-2 text-sm">
                    <Play className="h-4 w-4" /> بدء التنفيذ
                  </button>
                  <button type="button" disabled={busy === order.id}
                    onClick={() => updateStatus(order.id, 'completed', String(order.estimated_price))}
                    className="btn-primary py-2 text-sm">
                    <Flag className="h-4 w-4" /> إكمال
                  </button>
                  <button type="button" disabled={busy === order.id}
                    onClick={() => updateStatus(order.id, 'not_completed')}
                    className="btn-secondary py-2 text-sm text-orange-700">
                    <XCircle className="h-4 w-4" /> لم يكتمل
                  </button>
                </>
              )}
              {order.status === 'in_progress' && (
                <>
                  <button type="button" disabled={busy === order.id}
                    onClick={() => updateStatus(order.id, 'completed', String(order.estimated_price))}
                    className="btn-primary py-2 text-sm">
                    <Flag className="h-4 w-4" /> إكمال
                  </button>
                  <button type="button" disabled={busy === order.id}
                    onClick={() => updateStatus(order.id, 'not_completed')}
                    className="btn-secondary py-2 text-sm text-orange-700">
                    <XCircle className="h-4 w-4" /> لم يكتمل
                  </button>
                </>
              )}
              {order.status === 'not_completed' && (
                <>
                  <button type="button" disabled={busy === order.id}
                    onClick={() => updateStatus(order.id, 'in_progress')}
                    className="btn-secondary py-2 text-sm">
                    <Play className="h-4 w-4" /> متابعة التنفيذ
                  </button>
                  <button type="button" disabled={busy === order.id}
                    onClick={() => updateStatus(order.id, 'completed', String(order.estimated_price))}
                    className="btn-primary py-2 text-sm">
                    <Flag className="h-4 w-4" /> إكمال الآن
                  </button>
                </>
              )}
              {order.status === 'completed' && (
                <div className="flex flex-col gap-2 items-end">
                  <span className="flex items-center gap-1 text-sm text-emerald-600">
                    <Check className="h-4 w-4" /> مكتمل
                  </span>
                  <div className="flex flex-wrap gap-1">
                    <button type="button" disabled={busy === order.id}
                      onClick={() => updateStatus(order.id, 'revert_in_progress')}
                      className="text-xs btn-secondary py-1 px-2">
                      <RotateCcw className="h-3 w-3" /> قيد التنفيذ
                    </button>
                    <button type="button" disabled={busy === order.id}
                      onClick={() => updateStatus(order.id, 'revert_accepted')}
                      className="text-xs btn-secondary py-1 px-2">
                      <RotateCcw className="h-3 w-3" /> مقبول
                    </button>
                    <button type="button" disabled={busy === order.id}
                      onClick={() => updateStatus(order.id, 'revert_not_completed')}
                      className="text-xs btn-secondary py-1 px-2 text-orange-700">
                      <XCircle className="h-3 w-3" /> لم يكتمل
                    </button>
                  </div>
                </div>
              )}
            </div>
          </div>
        ))}
        {!orders.length && (
          <p className="text-center text-slate-500 py-12">لا توجد طلبات مخصصة لك</p>
        )}
      </div>
    </div>
  )
}
