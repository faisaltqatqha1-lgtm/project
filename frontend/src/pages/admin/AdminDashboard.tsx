import { useEffect, useState } from 'react'
import { Users, Package, Shield, Clock } from 'lucide-react'
import { api } from '../../api/client'
import { Link } from 'react-router-dom'

interface DashboardStats {
  users: { total: number; customers: number; providers: number }
  orders: { total: number; pending: number; in_progress: number; completed: number; this_week: number }
  providers_pending_kyc: number
}

export default function AdminDashboard() {
  const [stats, setStats] = useState<DashboardStats | null>(null)

  useEffect(() => {
    api.get('/core/admin/dashboard/').then((r) => setStats(r.data))
  }, [])

  if (!stats) return <p className="text-slate-500">جاري التحميل...</p>

  const cards = [
    { icon: Users, label: 'المستخدمون', value: stats.users.total, sub: `${stats.users.customers} عميل · ${stats.users.providers} حرفي`, to: '/admin/users' },
    { icon: Package, label: 'الطلبات', value: stats.orders.total, sub: `${stats.orders.pending} قيد الانتظار`, to: '/admin/orders' },
    { icon: Shield, label: 'KYC معلّق', value: stats.providers_pending_kyc, sub: 'حرفيون بانتظار التوثيق', to: '/admin/users?kyc=pending' },
    { icon: Clock, label: 'طلبات الأسبوع', value: stats.orders.this_week, sub: `${stats.orders.completed} مكتملة`, to: '/admin/orders' },
  ]

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">لوحة المدير</h1>
      <p className="text-slate-500">تحكم كامل بالمنصة: المستخدمون، الخدمات، الطلبات، والحظر</p>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {cards.map(({ icon: Icon, label, value, sub, to }) => (
          <Link key={label} to={to} className="card hover:border-brand-300 transition">
            <Icon className="h-8 w-8 text-brand-600 mb-2" />
            <p className="text-2xl font-bold">{value}</p>
            <p className="font-medium">{label}</p>
            <p className="text-xs text-slate-500 mt-1">{sub}</p>
          </Link>
        ))}
      </div>
      <div className="grid gap-4 sm:grid-cols-3">
        <Link to="/admin/services" className="card text-center hover:bg-brand-50 dark:hover:bg-brand-950">إدارة الخدمات والتصنيفات</Link>
        <Link to="/admin/deletions" className="card text-center hover:bg-brand-50 dark:hover:bg-brand-950">طلبات حذف خدمات الحرفيين</Link>
        <Link to="/admin/users" className="card text-center hover:bg-brand-50 dark:hover:bg-brand-950">حظر · توثيق · تفعيل</Link>
      </div>
    </div>
  )
}
