import { Outlet } from 'react-router-dom'
import { useAuth } from '../../lib/auth'
import { AdminSidebar } from './AdminSidebar'
import { TopNav } from './TopNav'

export function PublicLayout() {
  return (
    <div className="min-h-screen">
      <TopNav />
      <Outlet />
    </div>
  )
}

export function AuthLayout() {
  return (
    <div className="min-h-screen">
      <Outlet />
    </div>
  )
}

export function AdminLayout() {
  const { account } = useAuth()

  return (
    <div className="min-h-screen bg-background lg:flex">
      <AdminSidebar />
      <main className="min-w-0 flex-1">
        <div className="border-b border-outline/10 bg-surface-low px-5 py-4 lg:hidden">
          <p className="text-[10px] font-bold uppercase tracking-[0.28em] text-muted">
            Control Tower
          </p>
          <h1 className="mt-1 font-headline text-2xl font-bold text-ink">
            {account?.role === 'MANAGER' ? 'Bảng điều khiển quản trị' : 'Bảng điều phối vận hành'}
          </h1>
        </div>
        <Outlet />
      </main>
    </div>
  )
}
