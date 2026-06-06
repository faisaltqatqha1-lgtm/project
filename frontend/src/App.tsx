import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { useEffect } from 'react'
import Navbar from './components/Layout/Navbar'
import DashboardLayout from './components/Layout/DashboardLayout'
import Home from './pages/Home'
import Login from './pages/Login'
import Register from './pages/Register'
import Services from './pages/Services'
import CreateOrder from './pages/CreateOrder'
import CustomerHome from './pages/customer/CustomerHome'
import OrdersDashboard from './pages/customer/OrdersDashboard'
import ComparePage from './pages/customer/ComparePage'
import PaintingPage from './pages/customer/PaintingPage'
import FavoritesPage from './pages/customer/FavoritesPage'
import NotificationsPage from './pages/customer/NotificationsPage'
import ChatPage from './pages/customer/ChatPage'
import WorkersPage from './pages/customer/WorkersPage'
import ProviderDashboard from './pages/ProviderDashboard'
import ProviderOrders from './pages/provider/ProviderOrders'
import ProviderPricing from './pages/provider/ProviderPricing'
import ProviderPortfolio from './pages/provider/ProviderPortfolio'
import ProviderSettings from './pages/provider/ProviderSettings'
import AdminDashboard from './pages/admin/AdminDashboard'
import AdminUsers from './pages/admin/AdminUsers'
import AdminServices from './pages/admin/AdminServices'
import AdminOrders from './pages/admin/AdminOrders'
import AdminDeletionRequests from './pages/admin/AdminDeletionRequests'
import RoleRoute from './components/RoleRoute'
import { useAuthStore } from './store/authStore'
import { useThemeStore } from './store/themeStore'

function PrivateRoute({ children }: { children: React.ReactNode }) {
  const isAuth = useAuthStore((s) => s.isAuthenticated)
  return isAuth() ? <>{children}</> : <Navigate to="/login" />
}

function RoleRedirect() {
  const user = useAuthStore((s) => s.user)
  if (!user) return <Navigate to="/login" />
  if (user.role === 'provider') return <Navigate to="/provider" replace />
  if (user.role === 'admin') return <Navigate to="/admin" replace />
  return <Navigate to="/app" replace />
}

function PublicLayout({ children }: { children: React.ReactNode }) {
  return (
    <>
      <Navbar />
      {children}
      <footer className="border-t border-slate-200 py-8 text-center text-sm text-slate-500 dark:border-slate-800">
        © 2026 خدّامك Khadamak
      </footer>
    </>
  )
}

export default function App() {
  const dark = useThemeStore((s) => s.dark)

  useEffect(() => {
    document.documentElement.classList.toggle('dark', dark)
    document.documentElement.lang = 'ar'
    document.documentElement.dir = 'rtl'
  }, [dark])

  return (
    <BrowserRouter>
      <Routes>
        {/* صفحات عامة — بدون تسجيل دخول */}
        <Route path="/" element={<PublicLayout><Home /></PublicLayout>} />
        <Route path="/login" element={<PublicLayout><Login /></PublicLayout>} />
        <Route path="/register" element={<PublicLayout><Register /></PublicLayout>} />
        <Route path="/services" element={<PublicLayout><Services /></PublicLayout>} />
        <Route path="/dashboard" element={<PrivateRoute><RoleRedirect /></PrivateRoute>} />

        {/* لوحة مدير المنصة */}
        <Route path="/admin" element={<RoleRoute role="admin"><DashboardLayout role="admin" /></RoleRoute>}>
          <Route index element={<AdminDashboard />} />
          <Route path="users" element={<AdminUsers />} />
          <Route path="services" element={<AdminServices />} />
          <Route path="orders" element={<AdminOrders />} />
          <Route path="deletions" element={<AdminDeletionRequests />} />
        </Route>

        {/* تطبيق العميل — شريط جانبي وقائمة سفلية على الجوال */}
        <Route path="/app" element={<RoleRoute role="customer"><DashboardLayout role="customer" /></RoleRoute>}>
          <Route index element={<CustomerHome />} />
          <Route path="orders" element={<OrdersDashboard />} />
          <Route path="orders/new" element={<CreateOrder />} />
          <Route path="compare" element={<ComparePage />} />
          <Route path="painting" element={<PaintingPage />} />
          <Route path="workers" element={<WorkersPage />} />
          <Route path="favorites" element={<FavoritesPage />} />
          <Route path="notifications" element={<NotificationsPage />} />
          <Route path="chat" element={<ChatPage />} />
        </Route>

        {/* تطبيق الحرفي / مقدم الخدمة */}
        <Route path="/provider" element={<RoleRoute role="provider"><DashboardLayout role="provider" /></RoleRoute>}>
          <Route index element={<ProviderDashboard />} />
          <Route path="orders" element={<ProviderOrders />} />
          <Route path="pricing" element={<ProviderPricing />} />
          <Route path="portfolio" element={<ProviderPortfolio />} />
          <Route path="settings" element={<ProviderSettings />} />
        </Route>

        {/* روابط قديمة — إعادة توجيه للمسارات الجديدة */}
        <Route path="/orders" element={<Navigate to="/app/orders" />} />
        <Route path="/orders/new" element={<Navigate to="/app/orders/new" />} />

        <Route path="*" element={<Navigate to="/" />} />
      </Routes>
    </BrowserRouter>
  )
}
