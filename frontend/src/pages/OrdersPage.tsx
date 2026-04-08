import { useQueries, useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { booksApi, ordersApi, paymentsApi, shipmentsApi } from '../lib/api'
import { useAuth } from '../lib/auth'
import { Button } from '../components/ui/Button'
import { EmptyState } from '../components/ui/EmptyState'
import { Panel } from '../components/ui/Panel'
import { RecommendationShelf } from '../components/ui/RecommendationShelf'
import { StatusBadge } from '../components/ui/StatusBadge'
import {
  formatCurrency,
  formatDateTime,
  latestPaymentStatus,
  latestShipmentStatus,
  orderTotal,
} from '../lib/utils'

export function OrdersPage() {
  const { account, token } = useAuth()
  const ordersQuery = useQuery({
    queryKey: ['customer-orders'],
    queryFn: () => ordersApi.list(token!),
    enabled: !!token,
  })
  const booksQuery = useQuery({
    queryKey: ['orders-books'],
    queryFn: () => booksApi.list(),
  })

  const orderPaymentQueries = useQueries({
    queries: (ordersQuery.data ?? []).map((order) => ({
      queryKey: ['order-payments', order.id],
      queryFn: () => paymentsApi.byOrder(token!, order.id),
      enabled: !!token,
    })),
  })
  const orderShipmentQueries = useQueries({
    queries: (ordersQuery.data ?? []).map((order) => ({
      queryKey: ['order-shipments', order.id],
      queryFn: () => shipmentsApi.byOrder(token!, order.id),
      enabled: !!token,
    })),
  })

  const orders = ordersQuery.data ?? []
  const booksById = Object.fromEntries((booksQuery.data ?? []).map((book) => [book.id, book]))
  const purchasedBookIds = Array.from(
    new Set(orders.flatMap((order) => order.items.map((item) => item.book_id))),
  )

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
          Orders
        </p>
        <h1 className="mt-4 font-headline text-5xl font-bold text-ink">
          Lịch sử đơn hàng và trạng thái giao nhận
        </h1>
      </section>

      <section className="mt-12">
        {orders.length === 0 ? (
          <EmptyState
            description="Sau lần checkout đầu tiên, mọi đơn hàng sẽ xuất hiện tại đây."
            title="Bạn chưa có đơn hàng nào"
          />
        ) : (
          <div className="space-y-5">
            {orders.map((order, index) => {
              const payments = orderPaymentQueries[index]?.data ?? []
              const shipments = orderShipmentQueries[index]?.data ?? []

              return (
                <Panel key={order.id}>
                  <div className="flex flex-col gap-5 lg:flex-row lg:items-start lg:justify-between">
                    <div>
                      <div className="flex flex-wrap items-center gap-3">
                        <h2 className="font-headline text-3xl font-bold text-ink">
                          Đơn #{order.id}
                        </h2>
                        <StatusBadge status={order.status} />
                      </div>
                      <p className="mt-3 text-sm text-muted">
                        Tạo lúc {formatDateTime(order.created_at)}
                      </p>
                      <div className="mt-5 flex flex-wrap gap-2">
                        {order.items.slice(0, 4).map((item) => (
                          <span
                            className="rounded-full bg-surface-low px-3 py-1 text-sm text-muted"
                            key={item.id}
                          >
                            {booksById[item.book_id]?.title || `Sách #${item.book_id}`} ×{' '}
                            {item.quantity}
                          </span>
                        ))}
                      </div>
                    </div>
                    <div className="grid gap-3 sm:grid-cols-3">
                      <div className="rounded-pane bg-surface-low px-4 py-3">
                        <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                          Giá trị
                        </p>
                        <p className="mt-2 font-bold text-ink">
                          {formatCurrency(orderTotal(order))}
                        </p>
                      </div>
                      <div className="rounded-pane bg-surface-low px-4 py-3">
                        <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                          Thanh toán
                        </p>
                        <div className="mt-2">
                          <StatusBadge status={latestPaymentStatus(payments)} />
                        </div>
                      </div>
                      <div className="rounded-pane bg-surface-low px-4 py-3">
                        <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                          Giao nhận
                        </p>
                        <div className="mt-2">
                          <StatusBadge status={latestShipmentStatus(shipments)} />
                        </div>
                      </div>
                    </div>
                  </div>
                  <div className="mt-6 flex justify-end">
                    <Link to={`/orders/${order.id}`}>
                      <Button variant="secondary">Xem chi tiết</Button>
                    </Link>
                  </div>
                </Panel>
              )
            })}
          </div>
        )}
      </section>

      <section className="mt-10">
        <RecommendationShelf
          customerId={account?.profile_id ?? undefined}
          excludeBookIds={purchasedBookIds}
          placement="orders"
          token={token}
        />
      </section>
    </div>
  )
}
