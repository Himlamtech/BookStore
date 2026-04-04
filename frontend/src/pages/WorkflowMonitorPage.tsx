import { useQuery } from '@tanstack/react-query'
import { customersApi, ordersApi, paymentsApi, shipmentsApi } from '../lib/api'
import { useAuth } from '../lib/auth'
import { MetricCard } from '../components/ui/MetricCard'
import { Panel } from '../components/ui/Panel'
import { StatusBadge } from '../components/ui/StatusBadge'
import {
  formatCurrency,
  formatDateTime,
  latestPaymentStatus,
  latestShipmentStatus,
  orderTotal,
  paymentForOrder,
  shipmentForOrder,
} from '../lib/utils'

export function WorkflowMonitorPage() {
  const { token } = useAuth()
  const customersQuery = useQuery({
    queryKey: ['manager-workflows-customers'],
    queryFn: () => customersApi.list(token!),
    enabled: !!token,
  })
  const ordersQuery = useQuery({
    queryKey: ['manager-workflows-orders'],
    queryFn: () => ordersApi.list(token!),
    enabled: !!token,
  })
  const paymentsQuery = useQuery({
    queryKey: ['manager-workflows-payments'],
    queryFn: () => paymentsApi.list(token!),
    enabled: !!token,
  })
  const shipmentsQuery = useQuery({
    queryKey: ['manager-workflows-shipments'],
    queryFn: () => shipmentsApi.list(token!),
    enabled: !!token,
  })

  const customersById = Object.fromEntries(
    (customersQuery.data ?? []).map((customer) => [customer.id, customer]),
  )
  const orders = ordersQuery.data ?? []
  const payments = paymentsQuery.data ?? []
  const shipments = shipmentsQuery.data ?? []

  const rows = orders.map((order) => ({
    order,
    paymentStatus: latestPaymentStatus(paymentForOrder(payments, order.id)),
    shipmentStatus: latestShipmentStatus(shipmentForOrder(shipments, order.id)),
  }))

  const blockedRows = rows.filter(
    (row) =>
      ['FAILED', 'CANCELLED'].includes(row.paymentStatus) ||
      ['FAILED', 'CANCELLED'].includes(row.shipmentStatus),
  )
  const activeRows = rows.filter(
    (row) =>
      !['DELIVERED', 'CANCELLED'].includes(row.shipmentStatus) &&
      row.order.status !== 'CANCELLED',
  )

  return (
    <div className="page-frame pb-20 pt-8 lg:px-10">
      <section className="rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
          Workflow
        </p>
        <h1 className="mt-4 font-headline text-5xl font-bold text-ink">
          Theo dõi trạng thái đơn hàng
        </h1>
      </section>

      <section className="mt-10 grid gap-5 md:grid-cols-3">
        <MetricCard
          detail="Tổng workflow đang được theo dõi."
          icon="hub"
          label="Workflow"
          value={String(rows.length)}
        />
        <MetricCard
          detail="Luồng chưa hoàn tất hoặc chưa hủy."
          icon="pending_actions"
          label="Đang hoạt động"
          value={String(activeRows.length)}
        />
        <MetricCard
          detail="Luồng có lỗi hoặc đã hủy."
          icon="warning"
          label="Cần chú ý"
          tone="dark"
          value={String(blockedRows.length)}
        />
      </section>

      <section className="mt-12">
        <Panel>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Overview
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                Tổng quan workflow
              </h2>
            </div>
          </div>
          <div className="mt-8 overflow-x-auto">
            <table className="min-w-full text-left text-sm">
              <thead className="border-b border-outline/10 text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                <tr>
                  <th className="px-4 py-3">Đơn</th>
                  <th className="px-4 py-3">Khách hàng</th>
                  <th className="px-4 py-3">Giá trị</th>
                  <th className="px-4 py-3">Payment</th>
                  <th className="px-4 py-3">Shipment</th>
                  <th className="px-4 py-3">Tạo lúc</th>
                </tr>
              </thead>
              <tbody>
                {rows.map((row) => (
                  <tr className="border-b border-outline/10" key={row.order.id}>
                    <td className="px-4 py-4">
                      <div>
                        <p className="font-bold text-ink">#{row.order.id}</p>
                        <p className="text-xs text-muted">{row.order.items.length} mặt hàng</p>
                      </div>
                    </td>
                    <td className="px-4 py-4 text-muted">
                      {customersById[row.order.customer_id]?.name || `KH #${row.order.customer_id}`}
                    </td>
                    <td className="px-4 py-4 font-semibold text-ink">
                      {formatCurrency(orderTotal(row.order))}
                    </td>
                    <td className="px-4 py-4">
                      <StatusBadge status={row.paymentStatus} />
                    </td>
                    <td className="px-4 py-4">
                      <StatusBadge status={row.shipmentStatus} />
                    </td>
                    <td className="px-4 py-4 text-muted">
                      {formatDateTime(row.order.created_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Panel>
      </section>
    </div>
  )
}
