import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { motion } from 'framer-motion'
import { LogIn } from 'lucide-react'
import { api, fetchCurrentUser } from '../api/client'
import { useAuthStore } from '../store/authStore'

export default function Login() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const setAuth = useAuthStore((s) => s.setAuth)
  const setUser = useAuthStore((s) => s.setUser)
  const [form, setForm] = useState({ username: '', password: '' })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setError('')
    try {
      const { data } = await api.post('/auth/login/', form)
      setAuth(data.user, data.access, data.refresh)
      try {
        const me = await fetchCurrentUser()
        setUser(me)
      } catch {
        /* رد تسجيل الدخول يحتوي بيانات المستخدم مسبقاً */
      }
      const role = data.user.role
      if (role === 'provider') navigate('/provider')
      else if (role === 'admin') navigate('/admin')
      else navigate('/app')
    } catch {
      setError('بيانات الدخول غير صحيحة')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center px-4 pt-16">
      <motion.div initial={{ opacity: 0, scale: 0.95 }} animate={{ opacity: 1, scale: 1 }} className="card w-full max-w-md">
        <div className="mb-6 text-center">
          <div className="mx-auto mb-4 flex h-14 w-14 items-center justify-center rounded-2xl bg-brand-600 text-2xl font-bold text-white">خ</div>
          <h1 className="text-2xl font-bold">{t('login')}</h1>
        </div>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="mb-1 block text-sm font-medium">{t('username')}</label>
            <input className="input" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} required />
          </div>
          <div>
            <label className="mb-1 block text-sm font-medium">{t('password')}</label>
            <input type="password" className="input" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
          </div>
          {error && <p className="text-sm text-red-500">{error}</p>}
          <button type="submit" disabled={loading} className="btn-primary w-full">
            <LogIn className="h-5 w-5" /> {loading ? '...' : t('login')}
          </button>
        </form>
        <p className="mt-6 text-center text-sm text-slate-500">
          {t('noAccount')} <Link to="/register" className="font-semibold text-brand-600">{t('register')}</Link>
        </p>
      </motion.div>
    </div>
  )
}

