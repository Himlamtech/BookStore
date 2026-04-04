export function EmptyState({
  title,
  description,
}: {
  title: string
  description: string
}) {
  return (
    <div className="rounded-pane border border-dashed border-outline/30 bg-surface-low px-6 py-10 text-center">
      <h3 className="font-headline text-xl font-bold text-ink">{title}</h3>
      <p className="mt-2 text-sm text-muted">{description}</p>
    </div>
  )
}
