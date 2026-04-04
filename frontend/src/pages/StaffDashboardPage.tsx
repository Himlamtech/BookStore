import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { useState } from 'react'
import { booksApi, customersApi, ordersApi, paymentsApi, shipmentsApi } from '../lib/api'
import { useAuth } from '../lib/auth'
import { ApiError } from '../lib/http'
import { Button } from '../components/ui/Button'
import { EmptyState } from '../components/ui/EmptyState'
import { MetricCard } from '../components/ui/MetricCard'
import { Notice } from '../components/ui/Notice'
import { Panel } from '../components/ui/Panel'
import { StatusBadge } from '../components/ui/StatusBadge'
import { formatCurrency, orderTotal } from '../lib/utils'

const nextShipmentStatus = (status: string) => {
  if (status === 'PENDING') {
    return 'PROCESSING'
  }
  if (status === 'PROCESSING') {
    return 'SHIPPED'
  }
  if (status === 'SHIPPED') {
    return 'DELIVERED'
  }
  return null
}

export function StaffDashboardPage() {
  const queryClient = useQueryClient()
  const { account, token } = useAuth()
  const [actionError, setActionError] = useState<string | null>(null)

  const booksQuery = useQuery({
    queryKey: ['staff-books'],
    queryFn: () => booksApi.list({ sort: 'stock-desc' }),
    enabled: !!token,
  })
  const customersQuery = useQuery({
    queryKey: ['staff-customers'],
    queryFn: () => customersApi.list(token!),
    enabled: !!token,
  })
  const ordersQuery = useQuery({
    queryKey: ['staff-orders'],
    queryFn: () => ordersApi.list(token!),
    enabled: !!token,
  })
  const paymentsQuery = useQuery({
    queryKey: ['staff-payments'],
    queryFn: () => paymentsApi.list(token!),
    enabled: !!token,
  })
  const shipmentsQuery = useQuery({
    queryKey: ['staff-shipments'],
    queryFn: () => shipmentsApi.list(token!),
    enabled: !!token,
  })

  const orderMutation = useMutation({
    mutationFn: ({
      orderId,
      status,
    }: {
      orderId: number
      status: 'CONFIRMED' | 'CANCELLED'
    }) => ordersApi.updateStatus(token!, orderId, { status }),
    onSuccess: async () => {
      setActionError(null)
      await queryClient.invalidateQueries({ queryKey: ['staff-orders'] })
    },
    onError: (error) => {
      setActionError(
        error instanceof ApiError ? error.message : 'Không thể cập nhật trạng thái đơn hàng.',
      )
    },
  })

  const shipmentMutation = useMutation({
    mutationFn: ({
      shipmentId,
      status,
    }: {
      shipmentId: number
      status: string
    }) => shipmentsApi.updateStatus(token!, shipmentId, { status }),
    onSuccess: async () => {
      setActionError(null)
      await queryClient.invalidateQueries({ queryKey: ['staff-shipments'] })
    },
    onError: (error) => {
      setActionError(
        error instanceof ApiError ? error.message : 'Không thể cập nhật trạng thái vận chuyển.',
      )
    },
  })

  const lowStockBooks = (booksQuery.data ?? []).filter((book) => book.stock <= 5).slice(0, 5)
  const orders = ordersQuery.data ?? []
  const payments = paymentsQuery.data ?? []
  const shipments = shipmentsQuery.data ?? []

  return (
    <div className="page-frame pb-20 pt-8 lg:px-10">
      <section className="rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
          Staff Dashboard
        </p>
        <h1 className="mt-4 font-headline text-5xl font-bold text-ink">
          Cockpit vận hành cho đội xử lý đơn hàng
        </h1>
      </section>

      <section className="mt-10 grid gap-5 md:grid-cols-4">
        <MetricCard
          detail="Khách hàng đang có trong hệ thống."
          icon="groups"
          label="Khách hàng"
          value={String(customersQuery.data?.length ?? 0)}
        />
        <MetricCard
          detail="Đơn đang hoạt động trong pipeline."
          icon="receipt_long"
          label="Đơn hàng"
          value={String(orders.filter((order) => order.status !== 'CANCELLED').length)}
        />
        <MetricCard
          detail="Bản ghi thanh toán quan sát được."
          icon="payments"
          label="Thanh toán"
          value={String(payments.length)}
        />
        <MetricCard
          detail="Lô vận chuyển đang mở."
          icon="local_shipping"
          label="Shipment"
          tone="dark"
          value={String(shipments.length)}
        />
      </section>

      {actionError && (
        <Notice
          className="mt-8"
          description={actionError}
          title="Không thể thực hiện thao tác vận hành"
          tone="danger"
        />
      )}

      <section className="mt-12 grid gap-8 xl:grid-cols-[1fr_1fr]">
        <Panel>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Order Queue
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">Đơn chờ xử lý</h2>
            </div>
            <span className="text-sm font-semibold text-muted">{orders.length} đơn</span>
          </div>
          <div className="mt-8 space-y-4">
            {orders.slice(0, 6).map((order) => (
              <article className="rounded-pane bg-surface-low p-5" key={order.id}>
                <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
                  <div>
                    <div className="flex flex-wrap items-center gap-3">
                      <p className="font-headline text-2xl font-bold text-ink">#{order.id}</p>
                      <StatusBadge status={order.status} />
                    </div>
                    <p className="mt-2 text-sm text-muted">
                      {order.items.length} mặt hàng · {formatCurrency(orderTotal(order))}
                    </p>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {order.status === 'PENDING' && (
                      <Button
                        disabled={orderMutation.isPending}
                        onClick={() =>
                          orderMutation.mutate({
                            orderId: order.id,
                            status: 'CONFIRMED',
                          })
                        }
                        variant="secondary"
                      >
                        Xác nhận
                      </Button>
                    )}
                    {order.status !== 'CANCELLED' && (
                      <Button
                        disabled={orderMutation.isPending}
                        onClick={() =>
                          orderMutation.mutate({
                            orderId: order.id,
                            status: 'CANCELLED',
                          })
                        }
                        variant="danger"
                      >
                        Hủy
                      </Button>
                    )}
                  </div>
                </div>
              </article>
            ))}
            {orders.length === 0 && (
              <EmptyState
                description="Đơn mới sẽ xuất hiện tại đây."
                title="Chưa có đơn hàng nào"
              />
            )}
          </div>
        </Panel>

        <Panel>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Logistics Lane
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                Luồng vận chuyển
              </h2>
            </div>
            <span className="text-sm font-semibold text-muted">{shipments.length} shipment</span>
          </div>
          <div className="mt-8 space-y-4">
            {shipments.slice(0, 6).map((shipment) => {
              const nextStatus = nextShipmentStatus(shipment.status)
              return (
                <article className="rounded-pane bg-surface-low p-5" key={shipment.id}>
                  <div className="flex flex-col gap-4 lg:flex-row lg:items-center lg:justify-between">
                    <div>
                      <div className="flex flex-wrap items-center gap-3">
                        <p className="font-headline text-2xl font-bold text-ink">
                          Shipment #{shipment.id}
                        </p>
                        <StatusBadge status={shipment.status} />
                      </div>
                      <p className="mt-2 text-sm text-muted">{shipment.address}</p>
                    </div>
                    <div className="flex flex-wrap gap-2">
                      {nextStatus && (
                        <Button
                          disabled={shipmentMutation.isPending}
                          onClick={() =>
                            shipmentMutation.mutate({
                              shipmentId: shipment.id,
                              status: nextStatus,
                            })
                          }
                          variant="secondary"
                        >
                          Chuyển sang {nextStatus}
                        </Button>
                      )}
                    </div>
                  </div>
                </article>
              )
            })}
            {shipments.length === 0 && (
              <EmptyState
                description="Luồng giao nhận sẽ xuất hiện sau khi có checkout thành công."
                title="Chưa có shipment nào"
              />
            )}
          </div>
        </Panel>
      </section>

      <section className="mt-12 grid gap-8 xl:grid-cols-[0.85fr_1.15fr]">
        <Panel>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Inventory Watch
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">Tồn kho thấp</h2>
            </div>
          </div>
          <div className="mt-8 space-y-4">
            {lowStockBooks.map((book) => (
              <div className="rounded-pane bg-surface-low p-5" key={book.id}>
                <p className="font-headline text-2xl font-bold text-ink">{book.title}</p>
                <p className="mt-1 text-sm text-muted">{book.author}</p>
                <div className="mt-4 flex items-center justify-between">
                  <span className="text-sm font-semibold text-walnut">
                    {formatCurrency(book.price)}
                  </span>
                  <StatusBadge status={book.stock > 0 ? 'LOW' : 'OUT'} />
                </div>
              </div>
            ))}
            {lowStockBooks.length === 0 && (
              <EmptyState
                description="Hiện chưa có đầu sách nào dưới ngưỡng cảnh báo."
                title="Kho đang ổn định"
              />
            )}
          </div>
        </Panel>

        <Panel className="bg-forest text-white">
          <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
            Shift Brief
          </p>
          <h2 className="mt-2 font-headline text-3xl font-bold">{account?.name}</h2>
          <div className="mt-8 grid gap-4 md:grid-cols-3">
            <div className="rounded-pane border border-white/10 bg-white/5 p-4">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                Pending
              </p>
              <p className="mt-2 text-3xl font-bold">
                {orders.filter((order) => order.status === 'PENDING').length}
              </p>
            </div>
            <div className="rounded-pane border border-white/10 bg-white/5 p-4">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                Shipment
              </p>
              <p className="mt-2 text-3xl font-bold">
                {shipments.filter((shipment) => shipment.status !== 'DELIVERED').length}
              </p>
            </div>
            <div className="rounded-pane border border-white/10 bg-white/5 p-4">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                Actionable
              </p>
              <p className="mt-2 text-3xl font-bold">
                {payments.filter((payment) => payment.status === 'RESERVED').length}
              </p>
            </div>
          </div>
        </Panel>
      </section>
    </div>
  )
}
