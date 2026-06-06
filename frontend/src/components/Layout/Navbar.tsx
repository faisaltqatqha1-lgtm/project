import { Link } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { Moon, Sun, Globe, Menu, X, LogOut } from 'lucide-react'
import { useState } from 'react'
import { useAuthStore } from '../../store/authStore'
import { useThemeStore } from '../../store/themeStore'

export default function Navbar() {
  const { t, i18n } = useTranslation()
  const { user, logout, isAuthenticated } = useAuthStore()
  const { dark, toggle } = useThemeStore()
  const [open, setOpen] = useState(false)

  const toggleLang = () => {
    const next = i18n.language === 'ar' ? 'en' : 'ar'
    i18n.changeLanguage(next)
    localStorage.setItem('lang', next)
    document.documentElement.lang = next
    document.documentElement.dir = next === 'ar' ? 'rtl' : 'ltr'
  }

  return (
    <nav className="fixed top-0 z-50 w-full glass">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-4 sm:px-6">
        <Link to="/" className="flex items-center gap-2">
          <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 text-lg font-bold text-white shadow-glow">
            خ
          </div>
          <span className="text-xl font-bold bg-gradient-to-l from-brand-600 to-brand-400 bg-clip-text text-transparent">
            {t('appName')}
          </span>
        </Link>

        <div className="hidden items-center gap-6 md:flex">
          <Link to="/services" className="text-sm font-medium hover:text-brand-600 transition">{t('services')}</Link>
          {isAuthenticated() && user?.role === 'customer' && (
            <Link to="/app" className="text-sm font-medium hover:text-brand-600 transition">{t('dashboard')}</Link>
          )}
          {isAuthenticated() && user?.role === 'provider' && (
            <Link to="/provider" className="text-sm font-medium hover:text-brand-600 transition">{t('dashboard')}</Link>
          )}
          {isAuthenticated() && user?.role === 'admin' && (
            <Link to="/admin" className="text-sm font-medium hover:text-brand-600 transition">لوحة المدير</Link>
          )}
        </div>

        <div className="flex items-center gap-2">
          <button onClick={toggleLang} className="rounded-lg p-2 hover:bg-slate-100 dark:hover:bg-slate-800" aria-label="language">
            <Globe className="h-5 w-5" />
          </button>
          <button onClick={toggle} className="rounded-lg p-2 hover:bg-slate-100 dark:hover:bg-slate-800" aria-label="theme">
            {dark ? <Sun className="h-5 w-5" /> : <Moon className="h-5 w-5" />}
          </button>
          {isAuthenticated() ? (
            <button onClick={logout} className="hidden rounded-lg p-2 hover:bg-red-50 text-red-600 md:flex">
              <LogOut className="h-5 w-5" />
            </button>
          ) : (
            <>
              <Link to="/login" className="hidden btn-secondary py-2 text-sm md:inline-flex">{t('login')}</Link>
              <Link to="/register" className="btn-primary py-2 text-sm">{t('register')}</Link>
            </>
          )}
          <button className="md:hidden rounded-lg p-2" onClick={() => setOpen(!open)}>
            {open ? <X /> : <Menu />}
          </button>
        </div>
      </div>
      {open && (
        <div className="border-t border-slate-200 px-4 py-4 dark:border-slate-800 md:hidden">
          <Link to="/services" className="block py-2" onClick={() => setOpen(false)}>{t('services')}</Link>
          {isAuthenticated() && user?.role === 'customer' && (
            <Link to="/app/orders" className="block py-2" onClick={() => setOpen(false)}>{t('orders')}</Link>
          )}
          {isAuthenticated() && user?.role === 'provider' && (
            <Link to="/provider/orders" className="block py-2" onClick={() => setOpen(false)}>{t('orders')}</Link>
          )}
        </div>
      )}
    </nav>
  )
}
