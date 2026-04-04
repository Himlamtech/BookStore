import { Link, NavLink } from 'react-router-dom'
import { useQuery } from '@tanstack/react-query'
import { cartsApi } from '../../lib/api'
import { roleHome, useAuth } from '../../lib/auth'
import { classNames } from '../../lib/utils'
import { Icon } from '../ui/Icon'
import { Button } from '../ui/Button'

const navClass = ({ isActive }: { isActive: boolean }) =>
  classNames(
    'text-sm font-semibold transition-colors',
    isActive ? 'text-walnut' : 'text-muted hover:text-walnut',
  )

export function TopNav() {
  const { account, token, logout } = useAuth()
  const isCustomer = account?.role === 'CUSTOMER' && !!account.profile_id && !!token

  const cartQuery = useQuery({
    queryKey: ['nav-cart', account?.profile_id],
    queryFn: () => cartsApi.itemCount(account!.profile_id!, token!),
    enabled: isCustomer,
  })

  return (
    <header className="sticky top-0 z-40 border-b border-outline/10 bg-background/90 backdrop-blur-xl">
      <div className="page-frame flex h-20 items-center justify-between gap-6">
        <div className="flex items-center gap-8">
          <Link className="font-headline text-2xl font-bold text-ink" to="/">
            Modern Curator Books
          </Link>
          <nav className="hidden items-center gap-5 lg:flex">
            <NavLink className={navClass} to="/">
              Cổng vào
            </NavLink>
            <NavLink className={navClass} to="/books">
              Khám phá
            </NavLink>
            {account?.role === 'CUSTOMER' && (
              <>
                <NavLink className={navClass} to="/orders">
                  Đơn hàng
                </NavLink>
                <NavLink className={navClass} to="/reviews">
                  Đánh giá
                </NavLink>
              </>
            )}
          </nav>
        </div>

        <div className="flex items-center gap-3">
          {account?.role === 'CUSTOMER' && (
            <Link
              className="relative rounded-full bg-surface-low p-2 text-muted transition hover:text-walnut"
              to="/cart"
            >
              <Icon name="shopping_cart" />
              <span className="absolute -right-1 -top-1 flex h-5 min-w-5 items-center justify-center rounded-full bg-walnut px-1 text-[10px] font-bold text-white">
                {cartQuery.data ?? 0}
              </span>
            </Link>
          )}

          {account ? (
            <>
              <Link
                className="hidden rounded-full bg-surface-low px-4 py-2 text-sm font-semibold text-muted md:block"
                to={roleHome(account.role)}
              >
                {account.name}
              </Link>
              <Button onClick={logout} variant="secondary">
                Đăng xuất
              </Button>
            </>
          ) : (
            <>
              <Link
                className="hidden rounded-station px-4 py-2.5 text-sm font-bold text-ink transition hover:bg-surface-low md:inline-flex"
                to="/customer/login"
              >
                Đăng nhập khách hàng
              </Link>
              <Link className="hidden text-sm font-semibold text-muted transition hover:text-walnut lg:inline-flex" to="/admin/login">
                Cổng admin
              </Link>
              <Link to="/customer/register">
                <Button>Đăng ký</Button>
              </Link>
            </>
          )}
        </div>
      </div>
    </header>
  )
}
