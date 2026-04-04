import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AdminLayout, AuthLayout, PublicLayout } from './components/layout/AppLayouts'
import {
  GuestOnlyRoute,
  ProtectedRoute,
} from './components/layout/RouteGuards'
import { BookDetailPage } from './pages/BookDetailPage'
import { BrowsePage } from './pages/BrowsePage'
import { CartPage } from './pages/CartPage'
import { CustomerDashboardPage } from './pages/CustomerDashboardPage'
import { FunnelAnalyticsPage } from './pages/FunnelAnalyticsPage'
import { LandingPage } from './pages/LandingPage'
import { LoginPage } from './pages/LoginPage'
import { ManagerDashboardPage } from './pages/ManagerDashboardPage'
import { OrderDetailPage } from './pages/OrderDetailPage'
import { OrdersPage } from './pages/OrdersPage'
import { RegisterPage } from './pages/RegisterPage'
import { ReviewsPage } from './pages/ReviewsPage'
import { StaffDashboardPage } from './pages/StaffDashboardPage'
import { WorkflowMonitorPage } from './pages/WorkflowMonitorPage'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<PublicLayout />}>
          <Route element={<GuestOnlyRoute lane="customer" />}>
            <Route path="/customer/login" element={<LoginPage lane="customer" />} />
            <Route path="/customer/register" element={<RegisterPage />} />
          </Route>
          <Route path="/" element={<LandingPage />} />
          <Route path="/books" element={<BrowsePage />} />
          <Route path="/books/:bookId" element={<BookDetailPage />} />
        </Route>

        <Route element={<AuthLayout />}>
          <Route element={<GuestOnlyRoute lane="admin" />}>
            <Route path="/admin/login" element={<LoginPage lane="admin" />} />
          </Route>
        </Route>

        <Route
          element={<ProtectedRoute lane="customer" roles={['CUSTOMER']} />}
        >
          <Route element={<PublicLayout />}>
            <Route path="/customer" element={<CustomerDashboardPage />} />
            <Route path="/cart" element={<CartPage />} />
            <Route path="/orders" element={<OrdersPage />} />
            <Route path="/orders/:orderId" element={<OrderDetailPage />} />
            <Route path="/reviews" element={<ReviewsPage />} />
          </Route>
        </Route>

        <Route
          element={<ProtectedRoute lane="admin" roles={['STAFF', 'MANAGER']} />}
        >
          <Route element={<AdminLayout />}>
            <Route path="/admin/staff" element={<StaffDashboardPage />} />
          </Route>
        </Route>

        <Route
          element={<ProtectedRoute lane="admin" roles={['MANAGER']} />}
        >
          <Route element={<AdminLayout />}>
            <Route path="/admin/manager" element={<ManagerDashboardPage />} />
            <Route path="/admin/funnel" element={<FunnelAnalyticsPage />} />
            <Route path="/admin/workflows" element={<WorkflowMonitorPage />} />
          </Route>
        </Route>

        <Route path="/login" element={<Navigate replace to="/customer/login" />} />
        <Route path="/register" element={<Navigate replace to="/customer/register" />} />
        <Route path="/staff" element={<Navigate replace to="/admin/staff" />} />
        <Route path="/manager" element={<Navigate replace to="/admin/manager" />} />
        <Route path="/manager/funnel" element={<Navigate replace to="/admin/funnel" />} />
        <Route
          path="/manager/workflows"
          element={<Navigate replace to="/admin/workflows" />}
        />

        <Route path="*" element={<Navigate replace to="/" />} />
      </Routes>
    </BrowserRouter>
  )
}
