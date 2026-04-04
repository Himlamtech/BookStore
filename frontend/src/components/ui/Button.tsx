import type { ButtonHTMLAttributes, PropsWithChildren } from 'react'
import { classNames } from '../../lib/utils'

type Variant = 'primary' | 'secondary' | 'ghost' | 'danger'

const variants: Record<Variant, string> = {
  primary:
    'bg-walnut text-white shadow-panel hover:bg-walnut/90 focus-visible:outline-walnut',
  secondary:
    'bg-surface-low text-ink soft-outline hover:bg-surface-high focus-visible:outline-outline',
  ghost:
    'bg-transparent text-ink hover:bg-surface-low focus-visible:outline-outline',
  danger:
    'bg-danger text-white hover:bg-danger/90 focus-visible:outline-danger',
}

export function Button({
  children,
  className,
  variant = 'primary',
  ...props
}: PropsWithChildren<
  ButtonHTMLAttributes<HTMLButtonElement> & { variant?: Variant }
>) {
  return (
    <button
      className={classNames(
        'inline-flex items-center justify-center gap-2 rounded-station px-4 py-2.5 text-sm font-bold transition duration-200 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 disabled:cursor-not-allowed disabled:opacity-50',
        variants[variant],
        className,
      )}
      {...props}
    >
      {children}
    </button>
  )
}
