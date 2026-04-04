import { classNames } from '../../lib/utils'

const toneByStatus: Record<string, string> = {
  PENDING: 'bg-amber/15 text-amber',
  RESERVED: 'bg-amber/15 text-amber',
  PROCESSING: 'bg-forest/15 text-forest',
  SHIPPED: 'bg-forest/15 text-forest',
  DELIVERED: 'bg-forest/15 text-forest',
  CONFIRMED: 'bg-forest/15 text-forest',
  COMPLETED: 'bg-forest/15 text-forest',
  CANCELLED: 'bg-danger/15 text-danger',
  FAILED: 'bg-danger/15 text-danger',
}

export function StatusBadge({
  status,
  className,
}: {
  status: string
  className?: string
}) {
  return (
    <span
      className={classNames(
        'inline-flex items-center rounded-full px-3 py-1 text-[10px] font-bold uppercase tracking-[0.2em]',
        toneByStatus[status] ?? 'bg-surface-high text-muted',
        className,
      )}
    >
      {status}
    </span>
  )
}
