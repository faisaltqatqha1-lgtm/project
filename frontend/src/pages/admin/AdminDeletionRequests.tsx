import { useEffect, useState } from 'react'
import { Check, X } from 'lucide-react'
import { api } from '../../api/client'

interface DeletionReq {
  id: number
  service_name: string
  provider_name: string
  price: string
  reason: string
  status: string
}

export default function AdminDeletionRequests() {
  const [items, setItems] = useState<DeletionReq[]>([])

  const load = () => {
    api.get('/services/admin/deletion-requests/', { params: { status: 'pending' } })
      .then((r) => setItems(r.data.results || r.data))
  }

  useEffect(() => { load() }, [])

  const review = async (id: number, action: 'approve' | 'reject') => {
    await api.post(`/services/admin/deletion-requests/${id}/${action}/`)
    load()
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">طلبات حذف خدمات الحرفيين</h1>
      <p className="text-slate-500">الحرفي يطلب الحذف — أنت توافق أو ترفض</p>
      <div className="space-y-3">
        {items.map((r) => (
          <div key={r.id} className="card">
            <p className="font-bold">{r.service_name}</p>
            <p className="text-sm text-slate-500">{r.provider_name} — {r.price} ر.س</p>
            {r.reason && <p className="text-sm mt-2">السبب: {r.reason}</p>}
            <div className="flex gap-2 mt-3">
              <button type="button" className="btn-primary text-sm" onClick={() => review(r.id, 'approve')}>
                <Check className="h-4 w-4" /> موافقة وحذف
              </button>
              <button type="button" className="btn-secondary text-sm" onClick={() => review(r.id, 'reject')}>
                <X className="h-4 w-4" /> رفض
              </button>
            </div>
          </div>
        ))}
        {!items.length && <p className="text-center text-slate-500 py-8">لا توجد طلبات معلّقة</p>}
      </div>
    </div>
  )
}
