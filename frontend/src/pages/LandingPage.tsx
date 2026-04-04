import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import {
  booksApi,
  catalogApi,
  ordersApi,
  paymentsApi,
  shipmentsApi,
} from '../lib/api'
import { roleHome, useAuth } from '../lib/auth'
import {
  formatCurrency,
  latestPaymentStatus,
  latestShipmentStatus,
  orderTotal,
  paymentForOrder,
  shipmentForOrder,
} from '../lib/utils'
import { BookCover } from '../components/ui/BookCover'
import { Button } from '../components/ui/Button'
import { MetricCard } from '../components/ui/MetricCard'
import { Notice } from '../components/ui/Notice'
import { StatusBadge } from '../components/ui/StatusBadge'

export function LandingPage() {
  const { account, token } = useAuth()
  const isOperationsEnabled = !!token && ['STAFF', 'MANAGER'].includes(account?.role ?? '')

  const booksQuery = useQuery({
    queryKey: ['landing-books'],
    queryFn: () => booksApi.list({ sort: 'newest' }),
  })
  const categoriesQuery = useQuery({
    queryKey: ['landing-categories'],
    queryFn: () => catalogApi.list(),
  })
  const ordersQuery = useQuery({
    queryKey: ['landing-orders', account?.role],
    queryFn: () => ordersApi.list(token!),
    enabled: isOperationsEnabled,
  })
  const paymentsQuery = useQuery({
    queryKey: ['landing-payments', account?.role],
    queryFn: () => paymentsApi.list(token!),
    enabled: isOperationsEnabled && account?.role === 'MANAGER',
  })
  const shipmentsQuery = useQuery({
    queryKey: ['landing-shipments', account?.role],
    queryFn: () => shipmentsApi.list(token!),
    enabled: isOperationsEnabled,
  })

  const operations =
    ordersQuery.data?.slice(0, 5).map((order) => ({
      order,
      paymentStatus: latestPaymentStatus(
        paymentForOrder(paymentsQuery.data ?? [], order.id),
      ),
      shipmentStatus: latestShipmentStatus(
        shipmentForOrder(shipmentsQuery.data ?? [], order.id),
      ),
    })) ?? []

  const books = booksQuery.data ?? []
  const categories = categoriesQuery.data ?? []
  const featuredBooks = books.slice(0, 3)

  const cards = [
    {
      eyebrow: 'Customer',
      title: 'Khách hàng',
      description: '',
      to:
        account?.role === 'CUSTOMER'
          ? '/customer'
          : account
            ? roleHome(account.role)
            : '/customer/login',
      cta: account?.role === 'CUSTOMER' ? 'Mở dashboard' : 'Đăng nhập',
      dark: false,
    },
    {
      eyebrow: 'Operations',
      title: 'Vận hành',
      description: '',
      to:
        account?.role === 'STAFF'
          ? '/admin/staff'
          : account
            ? roleHome(account.role)
            : '/admin/login',
      cta: account?.role === 'STAFF' ? 'Mở dashboard' : 'Staff Login',
      dark: false,
    },
    {
      eyebrow: 'Manager',
      title: 'Quản trị',
      description: '',
      to:
        account?.role === 'MANAGER'
          ? '/admin/manager'
          : account
            ? roleHome(account.role)
            : '/admin/login',
      cta: account?.role === 'MANAGER' ? 'Mở dashboard' : 'Manager Login',
      dark: true,
    },
  ]

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="grid gap-10 lg:grid-cols-[1.3fr_0.9fr] lg:items-center">
        <div className="space-y-8">
          <div className="space-y-4">
            <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
              Modern Curator Books
            </p>
            <h1 className="editorial-title max-w-2xl text-6xl leading-none md:text-7xl">
              Hiệu sách vận hành như một{' '}
              <span className="italic text-walnut">control tower</span>.
            </h1>
          </div>

          <div className="grid gap-4 sm:grid-cols-3">
            <MetricCard
              eyebrow="Danh mục"
              label="Tựa sách"
              value={String(books.length)}
              icon="menu_book"
            />
            <MetricCard
              eyebrow="Browse"
              label="Danh mục"
              value={String(categories.length)}
              icon="category"
            />
            <MetricCard
              eyebrow="Access"
              label="Phiên đăng nhập"
              value={account ? account.role : 'GUEST'}
              icon="login"
              tone={account?.role === 'MANAGER' ? 'dark' : 'light'}
            />
          </div>

          <div className="flex flex-wrap gap-3">
            <Link to={account ? roleHome(account.role) : '/customer/login'}>
              <Button>
                {account ? 'Mở không gian của tôi' : 'Đăng nhập khách hàng'}
              </Button>
            </Link>
            {!account && (
              <Link to="/admin/login">
                <Button variant="secondary">Admin Login</Button>
              </Link>
            )}
            {!account && (
              <Link to="/customer/register">
                <Button variant="secondary">Tạo tài khoản khách hàng</Button>
              </Link>
            )}
            <Link to="/books">
              <Button variant="ghost">Khám phá catalog</Button>
            </Link>
          </div>
        </div>

        <div className="grid gap-5">
          {cards.map((card) => (
            <Link
              className={`rounded-pane p-7 shadow-panel transition duration-200 hover:-translate-y-1 ${
                card.dark
                  ? 'bg-forest text-white'
                  : 'bg-surface-lowest text-ink'
              }`}
              key={card.title}
              to={card.to}
            >
              <p
                className={`text-[10px] font-bold uppercase tracking-[0.26em] ${
                  card.dark ? 'text-amber/75' : 'text-muted'
                }`}
              >
                {card.eyebrow}
              </p>
              <h2 className="mt-3 font-headline text-3xl font-bold">{card.title}</h2>
              <p
                className={`mt-6 text-sm font-bold ${
                  card.dark ? 'text-amber' : 'text-walnut'
                }`}
              >
                {card.cta}
              </p>
            </Link>
          ))}
        </div>
      </section>

      <section className="mt-16 grid gap-8 lg:grid-cols-[0.9fr_1.1fr]">
        <div className="glass-panel rounded-pane p-8 shadow-panel">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.26em] text-muted">
                Featured
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                Sách nổi bật
              </h2>
            </div>
            <Link className="text-sm font-bold text-walnut" to="/books">
              Xem toàn bộ
            </Link>
          </div>
          <div className="mt-8 grid gap-5 sm:grid-cols-3">
            {featuredBooks.map((book, index) => (
              <Link key={book.id} to={`/books/${book.id}`}>
                <BookCover
                  accent={index === 1 ? 'forest' : index === 2 ? 'amber' : 'walnut'}
                  author={book.author}
                  subtitle={`Mã #${book.id}`}
                  title={book.title}
                />
              </Link>
            ))}
          </div>
        </div>

        <div className="rounded-pane bg-surface-low p-8 shadow-panel">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.26em] text-muted">
                Snapshot vận hành
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                Order flow
              </h2>
            </div>
            {isOperationsEnabled && (
              <span className="rounded-full bg-forest/10 px-3 py-1 font-mono text-[10px] font-bold uppercase tracking-[0.2em] text-forest">
                Live
              </span>
            )}
          </div>

          {!isOperationsEnabled ? (
            <Notice
              action={
                <Link to="/admin/login">
                  <Button variant="secondary">Đăng nhập admin để xem</Button>
                </Link>
              }
              className="mt-8"
              description="Chỉ dành cho staff và manager."
              title="Order flow riêng cho Admin."
            />
          ) : operations.length === 0 ? (
            <Notice
              className="mt-8"
              description="Dữ liệu sẽ xuất hiện khi có đơn mới."
              title="Chưa có giao dịch."
            />
          ) : (
            <div className="mt-8 overflow-hidden rounded-pane border border-outline/10 bg-surface-lowest">
              <table className="min-w-full text-left text-sm">
                <thead className="bg-surface-low text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                  <tr>
                    <th className="px-4 py-3">Đơn</th>
                    <th className="px-4 py-3">Giá trị</th>
                    <th className="px-4 py-3">Thanh toán</th>
                    <th className="px-4 py-3">Vận chuyển</th>
                  </tr>
                </thead>
                <tbody>
                  {operations.map(({ order, paymentStatus, shipmentStatus }) => (
                    <tr className="border-t border-outline/10" key={order.id}>
                      <td className="px-4 py-4">
                        <div>
                          <p className="font-bold text-ink">#{order.id}</p>
                          <p className="text-xs text-muted">
                            {order.items.length} mặt hàng
                          </p>
                        </div>
                      </td>
                      <td className="px-4 py-4 font-semibold text-ink">
                        {formatCurrency(orderTotal(order))}
                      </td>
                      <td className="px-4 py-4">
                        <StatusBadge status={paymentStatus} />
                      </td>
                      <td className="px-4 py-4">
                        <StatusBadge status={shipmentStatus} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </section>
    </div>
  )
}
