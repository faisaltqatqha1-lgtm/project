import { Outlet, NavLink, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../../store/authStore'
import {
  Home, Package, Users, Heart, Bell, MessageCircle, Settings,
  LayoutDashboard, DollarSign, Image, LogOut, Menu, X, Scale,
  Paintbrush,
  Shield, Trash2,
} from 'lucide-react'
import { useState } from 'react'

type Role = 'customer' | 'provider' | 'admin'

const customerLinks = [
  { to: '/app', icon: Home, label: 'الرئيسية', end: true },
  { to: '/app/orders', icon: Package, label: 'طلباتي' },
  { to: '/app/compare', icon: Scale, label: 'مقارنة' },
  { to: '/app/painting', icon: Paintbrush, label: 'الدهان' },
  { to: '/app/workers', icon: Users, label: 'الحرفيون' },
  { to: '/app/favorites', icon: Heart, label: 'المفضلة' },
  { to: '/app/notifications', icon: Bell, label: 'إشعارات' },
  { to: '/app/chat', icon: MessageCircle, label: 'محادثات' },
]

const providerLinks = [
  { to: '/provider', icon: LayoutDashboard, label: 'لوحة التحكم', end: true },
  { to: '/provider/orders', icon: Package, label: 'الطلبات' },
  { to: '/provider/pricing', icon: DollarSign, label: 'خدماتي وأسعاري' },
  { to: '/provider/portfolio', icon: Image, label: 'معرض الأعمال' },
  { to: '/provider/settings', icon: Settings, label: 'الإعدادات' },
]

const adminLinks = [
  { to: '/admin', icon: LayoutDashboard, label: 'لوحة المدير', end: true },
  { to: '/admin/users', icon: Users, label: 'المستخدمون' },
  { to: '/admin/services', icon: DollarSign, label: 'الخدمات' },
  { to: '/admin/orders', icon: Package, label: 'الطلبات' },
  { to: '/admin/deletions', icon: Trash2, label: 'طلبات الحذف' },
]

export default function DashboardLayout({ role }: { role: Role }) {
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const links = role === 'admin' ? adminLinks : role === 'customer' ? customerLinks : providerLinks
  const roleLabel = role === 'admin' ? 'مدير' : role === 'customer' ? 'عميل' : 'حرفي'

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const nav = (
    <nav className="flex flex-col gap-1 p-4">
      <div className="mb-6 flex items-center gap-3 px-2">
        <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-brand-600 to-emerald-500 text-lg font-bold text-white">
          خ
        </div>
        <div>
          <p className="font-bold">خدّامك</p>
          <p className="text-xs text-slate-500">{user?.first_name || user?.username}</p>
        </div>
      </div>
      {links.map(({ to, icon: Icon, label, end }) => (
        <NavLink
          key={to}
          to={to}
          end={end}
          onClick={() => setSidebarOpen(false)}
          className={({ isActive }) =>
            `flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium transition ${
              isActive
                ? 'bg-brand-600 text-white shadow-lg shadow-brand-600/25'
                : 'text-slate-600 hover:bg-slate-100 dark:text-slate-300 dark:hover:bg-slate-800'
            }`
          }
        >
          <Icon className="h-5 w-5" />
          {label}
        </NavLink>
      ))}
      <button
        onClick={handleLogout}
        className="mt-4 flex items-center gap-3 rounded-xl px-4 py-3 text-sm font-medium text-red-600 hover:bg-red-50 dark:hover:bg-red-950"
      >
        <LogOut className="h-5 w-5" />
        خروج
      </button>
    </nav>
  )

  return (
    <div className="flex min-h-screen bg-slate-50 dark:bg-slate-950">
      {/* القائمة الجانبية — شاشات كبيرة */}
      <aside className="hidden w-64 shrink-0 border-e border-slate-200 bg-white dark:border-slate-800 dark:bg-slate-900 lg:block">
        {nav}
      </aside>

      {/* قائمة منزلقة عند الضغط على الجوال */}
      {sidebarOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <div className="absolute inset-0 bg-black/50" onClick={() => setSidebarOpen(false)} />
          <aside className="absolute start-0 top-0 h-full w-64 bg-white dark:bg-slate-900 shadow-xl">
            <button className="absolute top-4 end-4 p-2" onClick={() => setSidebarOpen(false)}>
              <X className="h-5 w-5" />
            </button>
            {nav}
          </aside>
        </div>
      )}

      <div className="flex flex-1 flex-col">
        <header className="sticky top-0 z-40 flex items-center justify-between border-b border-slate-200 bg-white/80 px-4 py-3 backdrop-blur dark:border-slate-800 dark:bg-slate-900/80 lg:px-6">
          <button className="rounded-lg p-2 lg:hidden" onClick={() => setSidebarOpen(true)}>
            <Menu className="h-6 w-6" />
          </button>
          <h1 className="text-lg font-bold lg:hidden">خدّامك</h1>
          <div className="flex items-center gap-2 ms-auto">
            <span className="hidden rounded-full bg-brand-100 px-3 py-1 text-xs font-medium text-brand-700 dark:bg-brand-900 dark:text-brand-300 sm:inline flex items-center gap-1">
              {role === 'admin' && <Shield className="h-3 w-3" />}
              {roleLabel}
            </span>
          </div>
        </header>

        <main className="flex-1 overflow-auto p-4 pb-24 lg:p-6 lg:pb-6">
          <Outlet />
        </main>

        {/* شريط التنقل السفلي — جوال فقط */}
        <nav className="fixed bottom-0 left-0 right-0 z-40 flex justify-around border-t border-slate-200 bg-white py-2 dark:border-slate-800 dark:bg-slate-900 lg:hidden">
          {links.slice(0, 5).map(({ to, icon: Icon, label, end }) => (
            <NavLink
              key={to}
              to={to}
              end={end}
              className={({ isActive }) =>
                `flex flex-col items-center gap-0.5 px-2 py-1 text-[10px] ${
                  isActive ? 'text-brand-600' : 'text-slate-500'
                }`
              }
            >
              <Icon className="h-5 w-5" />
              <span>{label}</span>
            </NavLink>
          ))}
        </nav>
      </div>
    </div>
  )
}
