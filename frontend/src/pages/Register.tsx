import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useTranslation } from 'react-i18next'
import { motion } from 'framer-motion'
import { UserPlus } from 'lucide-react'
import { api, formatApiError } from '../api/client'

export default function Register() {
  const { t } = useTranslation()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    username: '', email: '', password: '', password_confirm: '',
    first_name: '', last_name: '', phone: '', role: 'customer',
  })
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (form.password !== form.password_confirm) {
      setError('كلمات المرور غير متطابقة')
      return
    }
    setLoading(true)
    setError('')
    try {
      await api.post('/auth/register/', form)
      navigate('/login')
    } catch (err) {
      setError(formatApiError(err, 'حدث خطأ في التسجيل'))
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center px-4 py-24">
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="card w-full max-w-lg">
        <h1 className="mb-6 text-center text-2xl font-bold">{t('register')}</h1>
        <form onSubmit={handleSubmit} className="grid gap-4 sm:grid-cols-2">
          <div className="sm:col-span-2">
            <label className="mb-1 block text-sm">{t('role')}</label>
            <div className="flex gap-3">
              {['customer', 'provider'].map((r) => (
                <button
                  key={r}
                  type="button"
                  onClick={() => setForm({ ...form, role: r })}
                  className={`flex-1 rounded-xl border py-2 text-sm font-medium transition ${
                    form.role === r ? 'border-brand-500 bg-brand-50 text-brand-700 dark:bg-brand-950' : 'border-slate-200 dark:border-slate-700'
                  }`}
                >
                  {t(r)}
                </button>
              ))}
            </div>
          </div>
          {[
            ['username', 'username'], ['email', 'email'], ['first_name', 'firstName'],
            ['last_name', 'lastName'], ['phone', 'phone'], ['password', 'password'],
          ].map(([key, label]) => (
            <div key={key}>
              <label className="mb-1 block text-sm">{t(label)}</label>
              <input
                type={key === 'password' ? 'password' : key === 'email' ? 'email' : 'text'}
                className="input"
                value={(form as Record<string, string>)[key]}
                onChange={(e) => setForm({ ...form, [key]: e.target.value })}
                required={key !== 'phone'}
              />
            </div>
          ))}
          <div>
            <label className="mb-1 block text-sm">تأكيد كلمة المرور</label>
            <input type="password" className="input" value={form.password_confirm}
              onChange={(e) => setForm({ ...form, password_confirm: e.target.value })} required />
          </div>
          {error && <p className="sm:col-span-2 text-sm text-red-500">{error}</p>}
          <button type="submit" disabled={loading} className="btn-primary sm:col-span-2 w-full">
            <UserPlus className="h-5 w-5" /> {t('register')}
          </button>
        </form>
        <p className="mt-4 text-center text-sm">
          {t('hasAccount')} <Link to="/login" className="text-brand-600 font-semibold">{t('login')}</Link>
        </p>
      </motion.div>
    </div>
  )
}

