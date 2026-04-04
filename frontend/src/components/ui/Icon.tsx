export function Icon({
  name,
  filled = false,
  className = '',
}: {
  name: string
  filled?: boolean
  className?: string
}) {
  return (
    <span
      className={`material-symbols-outlined ${className}`.trim()}
      style={{ fontVariationSettings: `'FILL' ${filled ? 1 : 0}` }}
    >
      {name}
    </span>
  )
}
