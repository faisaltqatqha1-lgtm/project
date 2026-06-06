import { Navigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import type { User } from '../api/client'

type Role = User['role']

/** يحمي الصفحة حسب الدور — عميل، حرفي، أو مدير */
export default function RoleRoute({
  role,
  children,
}: {
  role: Role
  children: React.ReactNode
}) {
  const user = useAuthStore((s) => s.user)
  const isAuth = useAuthStore((s) => s.isAuthenticated)

  if (!isAuth()) return <Navigate to="/login" replace />
  if (!user) return <Navigate to="/login" replace />
  if (user.role !== role) {
    if (user.role === 'admin') return <Navigate to="/admin" replace />
    if (user.role === 'provider') return <Navigate to="/provider" replace />
    return <Navigate to="/app" replace />
  }
  return <>{children}</>
}
