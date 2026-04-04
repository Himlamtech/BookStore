import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import {
  booksApi,
  cartsApi,
  customersApi,
  ordersApi,
  recommendationsApi,
} from '../lib/api'
import { useAuth } from '../lib/auth'
import { customerDashboardHeroImage } from '../lib/media'
import { BookCover } from '../components/ui/BookCover'
import { Button } from '../components/ui/Button'
import { EmptyState } from '../components/ui/EmptyState'
import { MetricCard } from '../components/ui/MetricCard'
import { Panel } from '../components/ui/Panel'
import { StatusBadge } from '../components/ui/StatusBadge'
import { formatCurrency, orderTotal, sortByNewest } from '../lib/utils'

export function CustomerDashboardPage() {
  const { account, token } = useAuth()
  const customerId = account?.profile_id ?? 0

  const customerQuery = useQuery({
    queryKey: ['customer-profile', customerId],
    queryFn: () => customersApi.get(customerId, token!),
    enabled: !!token && !!customerId,
  })
  const cartQuery = useQuery({
    queryKey: ['customer-cart', customerId],
    queryFn: () => cartsApi.get(customerId, token!),
    enabled: !!token && !!customerId,
  })
  const ordersQuery = useQuery({
    queryKey: ['customer-orders'],
    queryFn: () => ordersApi.list(token!),
    enabled: !!token,
  })
  const recommendationsQuery = useQuery({
    queryKey: ['customer-recommendations', customerId],
    queryFn: () => recommendationsApi.get(customerId, token!),
    enabled: !!token && !!customerId,
  })
  const booksQuery = useQuery({
    queryKey: ['customer-books'],
    queryFn: () => booksApi.list({ sort: 'newest' }),
  })

  const books = booksQuery.data ?? []
  const booksById = Object.fromEntries(books.map((book) => [book.id, book]))
  const orders = sortByNewest(ordersQuery.data ?? [])
  const cart = cartQuery.data

  const recommendedBooks =
    recommendationsQuery.data?.recommended_book_ids
      .map((id) => booksById[id])
      .filter(Boolean)
      .slice(0, 4) ?? []
  const fallbackBooks = books.slice(0, 4)
  const spotlight = recommendedBooks.length > 0 ? recommendedBooks : fallbackBooks

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="relative overflow-hidden rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <div className="absolute inset-y-0 right-0 hidden w-[38%] overflow-hidden lg:block">
          <img
            alt="Không gian hiệu sách minh họa"
            className="h-full w-full object-cover"
            decoding="async"
            loading="lazy"
            src={customerDashboardHeroImage}
          />
          <div className="absolute inset-0 bg-[linear-gradient(90deg,rgba(249,243,234,0.04),rgba(20,58,54,0.18))]" />
          <div className="absolute inset-0 bg-[radial-gradient(circle_at_top_left,rgba(255,255,255,0.24),transparent_40%)]" />
        </div>
        <div className="relative z-10 max-w-3xl">
          <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
            Dashboard
          </p>
          <h1 className="mt-4 font-headline text-5xl font-bold leading-tight text-ink">
            Xin chào {customerQuery.data?.name || account?.name}. {' '}
            <span className="italic text-walnut">Bộ sưu tập tiếp theo đang chờ bạn.</span>
          </h1>
          <div className="mt-8 flex flex-wrap gap-3">
            <Link to="/books">
              <Button>Khám phá sách mới</Button>
            </Link>
            <Link to="/orders">
              <Button variant="secondary">Theo dõi đơn hàng</Button>
            </Link>
          </div>
        </div>
      </section>

      <section className="mt-10 grid gap-5 md:grid-cols-3">
        <MetricCard
          detail="Đồng bộ từ cart-service."
          icon="shopping_cart"
          label="Mặt hàng trong giỏ"
          value={String(cart?.items.length ?? 0)}
        />
        <MetricCard
          detail="Đơn không bị hủy."
          icon="local_shipping"
          label="Đơn đang hoạt động"
          value={String(orders.filter((order) => order.status !== 'CANCELLED').length)}
        />
        <MetricCard
          detail="Đề xuất từ recommender-ai-service."
          icon="auto_stories"
          label="Sách gợi ý"
          value={String(spotlight.length)}
          tone="dark"
        />
      </section>

      <section className="mt-12 grid gap-8 lg:grid-cols-[1.1fr_0.9fr]">
        <div className="space-y-8">
          <Panel>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                  Featured
                </p>
                <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                  Gợi ý dành riêng cho bạn
                </h2>
              </div>
              <Link className="text-sm font-bold text-walnut" to="/reviews">
                Xem trung tâm review
              </Link>
            </div>
            <div className="mt-8 grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
              {spotlight.map((book, index) => (
                <div className="space-y-3" key={book.id}>
                  <Link to={`/books/${book.id}`}>
                    <BookCover
                      accent={index % 3 === 1 ? 'forest' : index % 3 === 2 ? 'amber' : 'walnut'}
                      author={book.author}
                      subtitle={`Kho ${book.stock}`}
                      title={book.title}
                    />
                  </Link>
                  <div className="rounded-pane bg-surface-low p-4">
                    <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                      Why This Book
                    </p>
                    <p className="mt-2 text-sm leading-6 text-muted">
                      {recommendationsQuery.data?.recommendations.find(
                        (item) => item.book_id === book.id,
                      )?.reason || 'Gợi ý dựa trên hồ sơ đọc và tín hiệu cộng đồng.'}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          </Panel>

          <Panel>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                  Recent Orders
                </p>
                <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                  Đơn gần đây
                </h2>
              </div>
              <Link className="text-sm font-bold text-walnut" to="/orders">
                Xem tất cả
              </Link>
            </div>
            <div className="mt-8 space-y-4">
              {orders.slice(0, 4).map((order) => (
                <Link
                  className="block rounded-pane bg-surface-low p-5 transition hover:-translate-y-0.5"
                  key={order.id}
                  to={`/orders/${order.id}`}
                >
                  <div className="flex items-center justify-between gap-4">
                    <div>
                      <p className="font-headline text-2xl font-bold text-ink">Đơn #{order.id}</p>
                      <p className="mt-1 text-sm text-muted">
                        {order.items.length} mặt hàng · {formatCurrency(orderTotal(order))}
                      </p>
                    </div>
                    <StatusBadge status={order.status} />
                  </div>
                </Link>
              ))}
              {orders.length === 0 && (
                <EmptyState
                  description="Khi bạn hoàn tất checkout, đơn hàng sẽ xuất hiện tại đây."
                  title="Chưa có đơn hàng nào"
                />
              )}
            </div>
          </Panel>
        </div>

        <div className="space-y-8">
          <Panel className="bg-forest text-white">
            <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
              Reader Profile
            </p>
            <h2 className="mt-2 font-headline text-3xl font-bold">
              {customerQuery.data?.name || account?.name}
            </h2>
            <p className="mt-3 text-sm text-white/72">{customerQuery.data?.email || account?.email}</p>
            <div className="mt-8 grid gap-4">
              <div className="rounded-pane border border-white/10 bg-white/5 p-4">
                <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                  Profile
                </p>
                <p className="mt-2 text-sm text-white/80">Khách hàng #{customerId}</p>
              </div>
              <div className="rounded-pane border border-white/10 bg-white/5 p-4">
                <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                  Orders
                </p>
                <p className="mt-2 text-sm text-white/80">{orders.length} đơn hàng</p>
              </div>
              <div className="rounded-pane border border-white/10 bg-white/5 p-4">
                <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                  AI Taste Profile
                </p>
                <p className="mt-2 text-sm leading-6 text-white/80">
                  {recommendationsQuery.data?.profile_summary || 'Hồ sơ đọc sẽ rõ hơn sau vài lần mua hoặc review.'}
                </p>
              </div>
            </div>
          </Panel>

          <Panel>
            <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
              Quick Links
            </p>
            <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
              Điều hướng nhanh
            </h2>
            <div className="mt-6 grid gap-4">
              <Link className="rounded-pane bg-surface-low px-5 py-4 font-semibold text-ink" to="/cart">
                Mở giỏ hàng hiện tại
              </Link>
              <Link className="rounded-pane bg-surface-low px-5 py-4 font-semibold text-ink" to="/reviews">
                Đánh giá và nhận đề xuất
              </Link>
              <Link className="rounded-pane bg-surface-low px-5 py-4 font-semibold text-ink" to="/books">
                Quay lại catalog
              </Link>
            </div>
          </Panel>
        </div>
      </section>
    </div>
  )
}
