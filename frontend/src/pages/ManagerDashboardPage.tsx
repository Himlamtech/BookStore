import { useQuery } from '@tanstack/react-query'
import { managersApi, staffApi } from '../lib/api'
import { useAuth } from '../lib/auth'
import { MetricCard } from '../components/ui/MetricCard'
import { Panel } from '../components/ui/Panel'

export function ManagerDashboardPage() {
  const { token } = useAuth()
  const overviewQuery = useQuery({
    queryKey: ['manager-overview'],
    queryFn: () => managersApi.reportOverview(token!),
    enabled: !!token,
  })
  const staffQuery = useQuery({
    queryKey: ['manager-staff-list'],
    queryFn: () => staffApi.list(token!),
    enabled: !!token,
  })
  const managersQuery = useQuery({
    queryKey: ['manager-manager-list'],
    queryFn: () => managersApi.list(token!),
    enabled: !!token,
  })

  const overview = overviewQuery.data
  const orderStatuses = Object.entries(overview?.order_statuses ?? {})
  const shipmentStatuses = Object.entries(overview?.shipment_statuses ?? {})

  return (
    <div className="page-frame pb-20 pt-8 lg:px-10">
      <section className="rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
          Manager Dashboard
        </p>
        <h1 className="mt-4 font-headline text-5xl font-bold text-ink">
          Bảng điều hành chiến lược
        </h1>
      </section>

      <section className="mt-10 grid gap-5 md:grid-cols-2 xl:grid-cols-4">
        <MetricCard
          detail="Tổng số đơn hàng đã ghi nhận."
          icon="receipt_long"
          label="Orders"
          value={String(overview?.total_orders ?? 0)}
        />
        <MetricCard
          detail="Số đơn có thanh toán xác nhận hoặc hoàn tất."
          icon="payments"
          label="Paid Orders"
          value={String(overview?.paid_orders ?? 0)}
        />
        <MetricCard
          detail="Tổng số shipment trong hệ thống."
          icon="local_shipping"
          label="Shipments"
          value={String(overview?.total_shipments ?? 0)}
        />
        <MetricCard
          detail="Doanh thu gom từ payment-service."
          icon="monitoring"
          label="Revenue"
          tone="dark"
          value={overview?.revenue ?? '0'}
        />
      </section>

      <section className="mt-12 grid gap-8 xl:grid-cols-[1.1fr_0.9fr]">
        <Panel>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Status
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                Cấu trúc trạng thái
              </h2>
            </div>
          </div>

          <div className="mt-8 grid gap-6 md:grid-cols-2">
            <div className="rounded-pane bg-surface-low p-5">
              <h3 className="font-headline text-2xl font-bold text-ink">Order status</h3>
              <div className="mt-5 space-y-4">
                {orderStatuses.map(([status, count]) => (
                  <div key={status}>
                    <div className="flex items-center justify-between text-sm">
                      <span className="font-semibold text-ink">{status}</span>
                      <span className="text-muted">{count}</span>
                    </div>
                    <div className="mt-2 h-2 rounded-full bg-surface-high">
                      <div
                        className="h-full rounded-full bg-walnut"
                        style={{
                          width: `${overview?.total_orders ? (count / overview.total_orders) * 100 : 0}%`,
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="rounded-pane bg-surface-low p-5">
              <h3 className="font-headline text-2xl font-bold text-ink">Shipment status</h3>
              <div className="mt-5 space-y-4">
                {shipmentStatuses.map(([status, count]) => (
                  <div key={status}>
                    <div className="flex items-center justify-between text-sm">
                      <span className="font-semibold text-ink">{status}</span>
                      <span className="text-muted">{count}</span>
                    </div>
                    <div className="mt-2 h-2 rounded-full bg-surface-high">
                      <div
                        className="h-full rounded-full bg-forest"
                        style={{
                          width: `${overview?.total_shipments ? (count / overview.total_shipments) * 100 : 0}%`,
                        }}
                      />
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </Panel>

        <Panel className="bg-forest text-white">
          <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
            Team
          </p>
          <h2 className="mt-2 font-headline text-3xl font-bold">Nhân sự điều hành</h2>
          <div className="mt-8 grid gap-4 md:grid-cols-2">
            <div className="rounded-pane border border-white/10 bg-white/5 p-5">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                Staff
              </p>
              <p className="mt-2 text-3xl font-bold">{staffQuery.data?.length ?? 0}</p>
              <div className="mt-4 space-y-2 text-sm text-white/72">
                {(staffQuery.data ?? []).slice(0, 4).map((member) => (
                  <p key={member.id}>
                    {member.name} · {member.role}
                  </p>
                ))}
              </div>
            </div>
            <div className="rounded-pane border border-white/10 bg-white/5 p-5">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                Managers
              </p>
              <p className="mt-2 text-3xl font-bold">{managersQuery.data?.length ?? 0}</p>
              <div className="mt-4 space-y-2 text-sm text-white/72">
                {(managersQuery.data ?? []).slice(0, 4).map((manager) => (
                  <p key={manager.id}>{manager.name}</p>
                ))}
              </div>
            </div>
          </div>
        </Panel>
      </section>
    </div>
  )
}
