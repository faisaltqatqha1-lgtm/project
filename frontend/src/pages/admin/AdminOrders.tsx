import { useEffect, useState } from 'react'
import { api } from '../../api/client'

interface Order {
  id: number
  order_number: string
  title: string
  status: string
  status_display?: string
  city: string
  customer_name?: string
}

export default function AdminOrders() {
  const [orders, setOrders] = useState<Order[]>([])
  const [statusFilter, setStatusFilter] = useState('')

  useEffect(() => {
    const params = statusFilter ? { status: statusFilter } : {}
    api.get('/orders/admin/all/', { params }).then((r) => setOrders(r.data.results || r.data))
  }, [statusFilter])

  const cancelOrder = async (id: number) => {
    await api.post(`/orders/${id}/update_status/`, { status: 'cancelled', reason: 'إلغاء إداري' })
    setOrders((prev) => prev.map((o) => (o.id === id ? { ...o, status: 'cancelled' } : o)))
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">جميع الطلبات</h1>
      <select className="input max-w-xs" value={statusFilter} onChange={(e) => setStatusFilter(e.target.value)}>
        <option value="">كل الحالات</option>
        <option value="pending">قيد الانتظار</option>
        <option value="accepted">مقبول</option>
        <option value="in_progress">قيد التنفيذ</option>
        <option value="completed">مكتمل</option>
        <option value="cancelled">ملغي</option>
      </select>
      <div className="space-y-3">
        {orders.map((o) => (
          <div key={o.id} className="card flex flex-wrap justify-between gap-2">
            <div>
              <p className="font-bold">{o.order_number} — {o.title}</p>
              <p className="text-sm text-slate-500">{o.customer_name} · {o.city} · {o.status_display || o.status}</p>
            </div>
            {o.status !== 'cancelled' && o.status !== 'completed' && (
              <button type="button" className="text-sm text-red-600" onClick={() => cancelOrder(o.id)}>إلغاء إداري</button>
            )}
          </div>
        ))}
        {!orders.length && <p className="text-slate-500 text-center py-8">لا توجد طلبات</p>}
      </div>
    </div>
  )
}
