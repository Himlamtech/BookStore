import { useQuery } from '@tanstack/react-query'
import { Link, useParams } from 'react-router-dom'
import { booksApi, ordersApi, paymentsApi, shipmentsApi } from '../lib/api'
import { useAuth } from '../lib/auth'
import { Button } from '../components/ui/Button'
import { EmptyState } from '../components/ui/EmptyState'
import { Panel } from '../components/ui/Panel'
import { StatusBadge } from '../components/ui/StatusBadge'
import { formatCurrency, formatDateTime, orderTotal } from '../lib/utils'

export function OrderDetailPage() {
  const { orderId } = useParams()
  const numericOrderId = Number(orderId)
  const { token } = useAuth()

  const orderQuery = useQuery({
    queryKey: ['order-detail', numericOrderId],
    queryFn: () => ordersApi.get(numericOrderId, token!),
    enabled: !!token && Number.isFinite(numericOrderId),
  })
  const paymentsQuery = useQuery({
    queryKey: ['order-detail-payments', numericOrderId],
    queryFn: () => paymentsApi.byOrder(token!, numericOrderId),
    enabled: !!token && Number.isFinite(numericOrderId),
  })
  const shipmentsQuery = useQuery({
    queryKey: ['order-detail-shipments', numericOrderId],
    queryFn: () => shipmentsApi.byOrder(token!, numericOrderId),
    enabled: !!token && Number.isFinite(numericOrderId),
  })
  const booksQuery = useQuery({
    queryKey: ['order-detail-books'],
    queryFn: () => booksApi.list(),
  })

  const order = orderQuery.data
  const booksById = Object.fromEntries((booksQuery.data ?? []).map((book) => [book.id, book]))

  if (!order) {
    return (
      <div className="page-frame py-16">
        <EmptyState
          description="Đơn hàng này không tồn tại hoặc bạn không có quyền xem."
          title="Không tìm thấy đơn hàng"
        />
      </div>
    )
  }

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <div className="flex flex-col gap-5 lg:flex-row lg:items-end lg:justify-between">
          <div>
            <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
              Chi tiết đơn hàng
            </p>
            <h1 className="mt-4 font-headline text-5xl font-bold text-ink">Đơn #{order.id}</h1>
            <p className="mt-3 text-base text-muted">Tạo lúc {formatDateTime(order.created_at)}</p>
          </div>
          <div className="flex items-center gap-3">
            <StatusBadge status={order.status} />
            <Link to="/orders">
              <Button variant="secondary">Quay lại danh sách</Button>
            </Link>
          </div>
        </div>
      </section>

      <section className="mt-12 grid gap-8 lg:grid-cols-[1.05fr_0.95fr]">
        <Panel>
          <h2 className="font-headline text-3xl font-bold text-ink">Mặt hàng</h2>
          <div className="mt-8 overflow-hidden rounded-pane border border-outline/10">
            <table className="min-w-full text-left text-sm">
              <thead className="bg-surface-low text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                <tr>
                  <th className="px-4 py-3">Sách</th>
                  <th className="px-4 py-3">Số lượng</th>
                  <th className="px-4 py-3">Đơn giá</th>
                  <th className="px-4 py-3">Thành tiền</th>
                </tr>
              </thead>
              <tbody>
                {order.items.map((item) => (
                  <tr className="border-t border-outline/10" key={item.id}>
                    <td className="px-4 py-4 font-semibold text-ink">
                      {booksById[item.book_id]?.title || `Sách #${item.book_id}`}
                    </td>
                    <td className="px-4 py-4 text-muted">{item.quantity}</td>
                    <td className="px-4 py-4 text-muted">
                      {formatCurrency(item.unit_price)}
                    </td>
                    <td className="px-4 py-4 font-semibold text-ink">
                      {formatCurrency(Number(item.unit_price) * item.quantity)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <div className="mt-6 flex justify-end font-headline text-2xl font-bold text-ink">
            Tổng: {formatCurrency(orderTotal(order))}
          </div>
        </Panel>

        <div className="space-y-8">
          <Panel>
            <h2 className="font-headline text-3xl font-bold text-ink">Thanh toán</h2>
            <div className="mt-6 space-y-4">
              {(paymentsQuery.data ?? []).map((payment) => (
                <div className="rounded-pane bg-surface-low p-5" key={payment.id}>
                  <div className="flex items-center justify-between gap-4">
                    <div>
                      <p className="font-semibold text-ink">
                        {payment.method} · {formatCurrency(payment.amount)}
                      </p>
                      <p className="mt-1 text-sm text-muted">
                        {formatDateTime(payment.created_at)}
                      </p>
                    </div>
                    <StatusBadge status={payment.status} />
                  </div>
                </div>
              ))}
              {(paymentsQuery.data ?? []).length === 0 && (
                <EmptyState
                  description="Luồng thanh toán chưa ghi nhận bản ghi nào cho đơn này."
                  title="Chưa có thông tin thanh toán"
                />
              )}
            </div>
          </Panel>

          <Panel>
            <h2 className="font-headline text-3xl font-bold text-ink">Vận chuyển</h2>
            <div className="mt-6 space-y-4">
              {(shipmentsQuery.data ?? []).map((shipment) => (
                <div className="rounded-pane bg-surface-low p-5" key={shipment.id}>
                  <div className="flex items-center justify-between gap-4">
                    <div>
                      <p className="font-semibold text-ink">{shipment.address}</p>
                      <p className="mt-1 text-sm text-muted">
                        {formatDateTime(shipment.created_at)}
                      </p>
                    </div>
                    <StatusBadge status={shipment.status} />
                  </div>
                </div>
              ))}
              {(shipmentsQuery.data ?? []).length === 0 && (
                <EmptyState
                  description="Chưa có tiến trình giao nhận nào cho đơn này."
                  title="Chưa có thông tin vận chuyển"
                />
              )}
            </div>
          </Panel>
        </div>
      </section>
    </div>
  )
}
