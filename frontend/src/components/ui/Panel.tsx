import type { PropsWithChildren } from 'react'
import { classNames } from '../../lib/utils'

export function Panel({
  children,
  className,
}: PropsWithChildren<{ className?: string }>) {
  return (
    <section className={classNames('paper-card p-6 md:p-8', className)}>
      {children}
    </section>
  )
}
