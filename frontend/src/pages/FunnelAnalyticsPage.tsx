import { useQuery } from '@tanstack/react-query'
import { ordersApi, paymentsApi, shipmentsApi } from '../lib/api'
import { useAuth } from '../lib/auth'
import { MetricCard } from '../components/ui/MetricCard'
import { Panel } from '../components/ui/Panel'

export function FunnelAnalyticsPage() {
  const { token } = useAuth()
  const ordersQuery = useQuery({
    queryKey: ['manager-funnel-orders'],
    queryFn: () => ordersApi.list(token!),
    enabled: !!token,
  })
  const paymentsQuery = useQuery({
    queryKey: ['manager-funnel-payments'],
    queryFn: () => paymentsApi.list(token!),
    enabled: !!token,
  })
  const shipmentsQuery = useQuery({
    queryKey: ['manager-funnel-shipments'],
    queryFn: () => shipmentsApi.list(token!),
    enabled: !!token,
  })

  const orders = ordersQuery.data ?? []
  const payments = paymentsQuery.data ?? []
  const shipments = shipmentsQuery.data ?? []

  const ordered = orders.length
  const paymentReserved = new Set(
    payments
      .filter((payment) => ['RESERVED', 'CONFIRMED', 'COMPLETED'].includes(payment.status))
      .map((payment) => payment.order_id),
  ).size
  const paymentCompleted = new Set(
    payments
      .filter((payment) => ['CONFIRMED', 'COMPLETED'].includes(payment.status))
      .map((payment) => payment.order_id),
  ).size
  const inLogistics = new Set(
    shipments
      .filter((shipment) =>
        ['PROCESSING', 'SHIPPED', 'DELIVERED'].includes(shipment.status),
      )
      .map((shipment) => shipment.order_id),
  ).size
  const delivered = new Set(
    shipments
      .filter((shipment) => shipment.status === 'DELIVERED')
      .map((shipment) => shipment.order_id),
  ).size

  const stages = [
    { label: 'Đơn tạo', value: ordered, color: 'bg-walnut' },
    { label: 'Payment reserve', value: paymentReserved, color: 'bg-amber' },
    { label: 'Thanh toán xác nhận', value: paymentCompleted, color: 'bg-forest' },
    { label: 'Vào logistics', value: inLogistics, color: 'bg-walnut-glow' },
    { label: 'Giao thành công', value: delivered, color: 'bg-forest' },
  ]

  return (
    <div className="page-frame pb-20 pt-8 lg:px-10">
      <section className="rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
          Funnel
        </p>
        <h1 className="mt-4 font-headline text-5xl font-bold text-ink">
          Phân tích chuyển đổi
        </h1>
      </section>

      <section className="mt-10 grid gap-5 md:grid-cols-5">
        {stages.map((stage) => (
          <MetricCard
            key={stage.label}
            label={stage.label}
            value={String(stage.value)}
          />
        ))}
      </section>

      <section className="mt-12 grid gap-8 xl:grid-cols-[1.15fr_0.85fr]">
        <Panel>
          <h2 className="font-headline text-3xl font-bold text-ink">Hành trình chuyển đổi</h2>
          <div className="mt-8 space-y-5">
            {stages.map((stage) => (
              <div key={stage.label}>
                <div className="flex items-center justify-between text-sm">
                  <span className="font-semibold text-ink">{stage.label}</span>
                  <span className="text-muted">{stage.value}</span>
                </div>
                <div className="mt-2 h-3 rounded-full bg-surface-high">
                  <div
                    className={`h-full rounded-full ${stage.color}`}
                    style={{
                      width: `${ordered ? Math.max((stage.value / ordered) * 100, 4) : 0}%`,
                    }}
                  />
                </div>
              </div>
            ))}
          </div>
        </Panel>

        <Panel className="bg-forest text-white">
          <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
            Summary
          </p>
          <h2 className="mt-2 font-headline text-3xl font-bold">Điểm rơi conversion</h2>
          <div className="mt-8 space-y-4 text-sm leading-7 text-white/72">
            <p>
              Từ đơn tạo sang payment reserve: {ordered ? Math.round((paymentReserved / ordered) * 100) : 0}%.
            </p>
            <p>
              Từ payment reserve sang xác nhận: {paymentReserved ? Math.round((paymentCompleted / paymentReserved) * 100) : 0}%.
            </p>
            <p>
              Từ logistics sang giao thành công: {inLogistics ? Math.round((delivered / inLogistics) * 100) : 0}%.
            </p>
          </div>
        </Panel>
      </section>
    </div>
  )
}
