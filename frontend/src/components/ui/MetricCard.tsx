import { Icon } from './Icon'
import { classNames } from '../../lib/utils'

type MetricTone = 'light' | 'dark'

export function MetricCard(props: {
  eyebrow?: string
  label: string
  value: string
  detail?: string
  icon?: string
  tone?: MetricTone
  className?: string
}) {
  const {
    eyebrow,
    label,
    value,
    icon,
    tone = 'light',
    className,
  } = props
  const toneClass =
    tone === 'dark'
      ? 'bg-forest text-white'
      : 'bg-surface-lowest text-ink border border-outline/10'

  return (
    <article className={classNames('rounded-pane p-6 shadow-panel', toneClass, className)}>
      <div className="flex items-start justify-between gap-4">
        <div>
          {eyebrow && (
            <p
              className={classNames(
                'text-[10px] font-bold uppercase tracking-[0.24em]',
                tone === 'dark' ? 'text-amber/80' : 'text-muted',
              )}
            >
              {eyebrow}
            </p>
          )}
          <h3 className="mt-2 font-headline text-xl font-bold">{label}</h3>
        </div>
        {icon && (
          <span
            className={classNames(
              'flex h-11 w-11 items-center justify-center rounded-2xl',
              tone === 'dark' ? 'bg-white/10 text-amber' : 'bg-surface-low text-walnut',
            )}
          >
            <Icon name={icon} />
          </span>
        )}
      </div>
      <p className="mt-6 font-headline text-4xl font-bold">{value}</p>
    </article>
  )
}
