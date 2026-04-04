import { NavLink } from 'react-router-dom'
import { useAuth } from '../../lib/auth'
import { classNames } from '../../lib/utils'
import { Icon } from '../ui/Icon'

type SidebarItem = {
  to: string
  icon: string
  label: string
}

const staffItems: SidebarItem[] = [
  { to: '/admin/staff', icon: 'monitoring', label: 'Điều phối vận hành' },
]

const managerItems: SidebarItem[] = [
  { to: '/admin/manager', icon: 'monitoring', label: 'Điều hành' },
  { to: '/admin/funnel', icon: 'waterfall_chart', label: 'Phễu' },
  { to: '/admin/workflows', icon: 'hub', label: 'Luồng việc' },
]

export function AdminSidebar() {
  const { account, logout } = useAuth()
  const items = account?.role === 'MANAGER' ? managerItems : staffItems

  return (
    <aside className="hidden min-h-screen w-72 flex-col border-r border-outline/10 bg-surface-low px-4 py-6 lg:flex">
      <div className="mb-8 flex items-center gap-3 px-3">
        <div className="flex h-11 w-11 items-center justify-center rounded-2xl bg-walnut-glow text-white shadow-panel">
          <Icon name="auto_awesome" />
        </div>
        <div>
          <p className="font-headline text-lg font-bold text-ink">Control Tower</p>
          <p className="text-[10px] font-bold uppercase tracking-[0.3em] text-muted">
            Data Storytelling
          </p>
        </div>
      </div>

      <nav className="flex-1 space-y-2">
        {items.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              classNames(
                'flex items-center gap-3 rounded-station px-4 py-3 text-sm font-bold transition',
                isActive
                  ? 'bg-surface-high text-walnut'
                  : 'text-muted hover:bg-surface-high hover:text-ink',
              )
            }
          >
            <Icon name={item.icon} />
            <span>{item.label}</span>
          </NavLink>
        ))}
      </nav>

      <div className="mt-8 rounded-pane bg-forest px-4 py-5 text-white shadow-panel">
        <p className="text-xs font-bold uppercase tracking-[0.25em] text-amber/80">
          Phiên hiện tại
        </p>
        <p className="mt-2 font-headline text-xl font-bold">{account?.name}</p>
        <p className="mt-1 text-sm text-white/70">{account?.email}</p>
        <button
          className="mt-5 inline-flex items-center gap-2 rounded-station bg-white/10 px-4 py-2 text-sm font-bold transition hover:bg-white/20"
          onClick={logout}
          type="button"
        >
          <Icon className="text-sm" name="logout" />
          Đăng xuất
        </button>
      </div>
    </aside>
  )
}
