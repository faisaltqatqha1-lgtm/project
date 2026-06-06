import { useEffect, useState } from 'react'
import { Bell, Package, CheckCircle } from 'lucide-react'
import { api } from '../../api/client'

interface Notification {
  id: number
  type: string
  title_ar: string
  body_ar: string
  is_read: boolean
  created_at: string
}

const ICONS: Record<string, React.ElementType> = {
  order_new: Package,
  order_accepted: CheckCircle,
  order_status: Package,
}

export default function NotificationsPage() {
  const [items, setItems] = useState<Notification[]>([])

  useEffect(() => {
    api.get('/notifications/').then((r) => setItems(r.data.results || r.data))
  }, [])

  const markAll = () => {
    api.post('/notifications/mark_all_read/').then(() => {
      setItems((prev) => prev.map((n) => ({ ...n, is_read: true })))
    })
  }

  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold">🔔 الإشعارات</h1>
        <button onClick={markAll} className="text-sm text-brand-600">قراءة الكل</button>
      </div>
      <div className="space-y-3">
        {items.map((n) => {
          const Icon = ICONS[n.type] || Bell
          return (
            <div
              key={n.id}
              className={`card flex gap-4 ${!n.is_read ? 'border-s-4 border-brand-500' : ''}`}
            >
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-full bg-brand-100 dark:bg-brand-900">
                <Icon className="h-5 w-5 text-brand-600" />
              </div>
              <div>
                <p className="font-bold">{n.title_ar}</p>
                <p className="text-sm text-slate-500">{n.body_ar}</p>
                <p className="mt-1 text-xs text-slate-400">
                  {new Date(n.created_at).toLocaleString('ar')}
                </p>
              </div>
            </div>
          )
        })}
        {!items.length && (
          <p className="py-12 text-center text-slate-500">لا توجد إشعارات</p>
        )}
      </div>
    </div>
  )
}
