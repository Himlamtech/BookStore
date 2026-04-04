import type { ReactNode } from 'react'
import { classNames } from '../../lib/utils'

type NoticeTone = 'neutral' | 'success' | 'warning' | 'danger'

const toneClass: Record<NoticeTone, string> = {
  neutral: 'border-outline/20 bg-surface-low text-muted',
  success: 'border-forest/20 bg-forest/10 text-forest',
  warning: 'border-amber/20 bg-amber/10 text-walnut',
  danger: 'border-danger/20 bg-danger/10 text-danger',
}

export function Notice({
  title,
  description,
  tone = 'neutral',
  action,
  className,
}: {
  title: string
  description: string
  tone?: NoticeTone
  action?: ReactNode
  className?: string
}) {
  return (
    <div
      className={classNames(
        'flex flex-col gap-4 rounded-pane border px-5 py-4 md:flex-row md:items-center md:justify-between',
        toneClass[tone],
        className,
      )}
    >
      <div>
        <p className="text-sm font-bold">{title}</p>
        <p className="mt-1 text-sm opacity-90">{description}</p>
      </div>
      {action}
    </div>
  )
}
