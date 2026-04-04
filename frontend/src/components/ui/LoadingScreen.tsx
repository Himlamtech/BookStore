export function LoadingScreen({ label = 'Đang tải dữ liệu...' }: { label?: string }) {
  return (
    <div className="page-frame flex min-h-[60vh] items-center justify-center">
      <div className="glass-panel rounded-pane px-6 py-4 text-sm font-semibold text-muted shadow-panel">
        {label}
      </div>
    </div>
  )
}
