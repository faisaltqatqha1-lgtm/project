import { useEffect, useState } from 'react'
import { Ban, CheckCircle, UserX, ShieldCheck } from 'lucide-react'
import { api, formatApiError } from '../../api/client'

interface AdminUser {
  id: number
  username: string
  email: string
  first_name: string
  last_name: string
  role: string
  is_active: boolean
  is_verified: boolean
  provider_kyc?: string
  provider_banned?: boolean
}

export default function AdminUsers() {
  const [users, setUsers] = useState<AdminUser[]>([])
  const [filter, setFilter] = useState('')
  const [error, setError] = useState('')

  const load = () => {
    const params = filter ? { role: filter } : {}
    api.get('/auth/admin/users/', { params }).then((r) => setUsers(r.data.results || r.data))
  }

  useEffect(() => { load() }, [filter])

  const action = async (id: number, endpoint: string, body?: object) => {
    setError('')
    try {
      await api.post(`/auth/admin/users/${id}/${endpoint}/`, body || {})
      load()
    } catch (err) {
      setError(formatApiError(err, 'فشل الإجراء'))
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold">إدارة المستخدمين</h1>
      <div className="flex gap-2 flex-wrap">
        {['', 'customer', 'provider', 'admin'].map((r) => (
          <button key={r || 'all'} type="button" onClick={() => setFilter(r)}
            className={`rounded-lg px-3 py-1 text-sm ${filter === r ? 'bg-brand-600 text-white' : 'bg-slate-100 dark:bg-slate-800'}`}>
            {r === '' ? 'الكل' : r === 'customer' ? 'عملاء' : r === 'provider' ? 'حرفيون' : 'مدراء'}
          </button>
        ))}
      </div>
      {error && <p className="text-sm text-red-500">{error}</p>}
      <div className="space-y-3">
        {users.map((u) => (
          <div key={u.id} className="card flex flex-wrap items-center justify-between gap-3">
            <div>
              <p className="font-bold">{u.first_name} {u.last_name} (@{u.username})</p>
              <p className="text-sm text-slate-500">{u.email} · {u.role}</p>
              {u.role === 'provider' && (
                <p className="text-xs mt-1">
                  KYC: {u.provider_kyc || '—'}
                  {u.provider_banned && <span className="text-red-600 ms-2">محظور</span>}
                </p>
              )}
            </div>
            <div className="flex flex-wrap gap-2">
              {!u.is_active && (
                <button type="button" className="btn-secondary text-xs" onClick={() => action(u.id, 'toggle_active')}>
                  <CheckCircle className="h-4 w-4" /> تفعيل
                </button>
              )}
              {u.is_active && u.role !== 'admin' && (
                <button type="button" className="btn-secondary text-xs" onClick={() => action(u.id, 'toggle_active')}>
                  <UserX className="h-4 w-4" /> إيقاف
                </button>
              )}
              {u.role === 'provider' && u.provider_kyc === 'pending' && (
                <>
                  <button type="button" className="btn-primary text-xs" onClick={() => action(u.id, 'kyc_approve')}>
                    <ShieldCheck className="h-4 w-4" /> توثيق
                  </button>
                  <button type="button" className="btn-secondary text-xs" onClick={() => action(u.id, 'kyc_reject')}>رفض</button>
                </>
              )}
              {u.role === 'provider' && !u.provider_banned && (
                <button type="button" className="text-xs text-red-600 flex items-center gap-1"
                  onClick={() => action(u.id, 'ban', { reason: 'مخالفة سياسة المنصة' })}>
                  <Ban className="h-4 w-4" /> حظر
                </button>
              )}
              {u.role === 'provider' && u.provider_banned && (
                <button type="button" className="btn-secondary text-xs" onClick={() => action(u.id, 'unban')}>رفع الحظر</button>
              )}
              {!u.is_verified && (
                <button type="button" className="btn-secondary text-xs" onClick={() => action(u.id, 'verify')}>تحقق</button>
              )}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
