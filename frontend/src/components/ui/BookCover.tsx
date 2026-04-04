import { useEffect, useState } from 'react'
import { getBookCoverImage } from '../../lib/media'
import { classNames } from '../../lib/utils'

export function BookCover({
  title,
  author,
  subtitle,
  accent = 'walnut',
  className,
}: {
  title: string
  author?: string
  subtitle?: string
  accent?: 'walnut' | 'forest' | 'amber'
  className?: string
}) {
  const accentClass = {
    walnut:
      'bg-gradient-to-br from-walnut/90 via-walnut/70 to-amber/60 text-white after:bg-[radial-gradient(circle_at_top,rgba(255,255,255,0.18),transparent_55%)]',
    forest:
      'bg-gradient-to-br from-forest via-forest/85 to-walnut/80 text-white after:bg-[radial-gradient(circle_at_top,rgba(255,255,255,0.12),transparent_50%)]',
    amber:
      'bg-gradient-to-br from-amber via-walnut-glow/70 to-walnut/80 text-white after:bg-[radial-gradient(circle_at_top,rgba(255,255,255,0.24),transparent_55%)]',
  }[accent]

  const overlayClass = {
    walnut: 'bg-[linear-gradient(180deg,rgba(22,18,16,0.14),rgba(22,18,16,0.78))]',
    forest: 'bg-[linear-gradient(180deg,rgba(8,26,23,0.12),rgba(8,26,23,0.82))]',
    amber: 'bg-[linear-gradient(180deg,rgba(58,33,12,0.08),rgba(48,30,17,0.68))]',
  }[accent]
  const imageUrl = getBookCoverImage(title, author)
  const [isImageReady, setIsImageReady] = useState(true)

  useEffect(() => {
    setIsImageReady(true)
  }, [imageUrl])

  return (
    <div
      className={classNames(
        'relative flex aspect-[3/4] flex-col justify-between overflow-hidden rounded-pane p-5 shadow-panel after:absolute after:inset-0 after:pointer-events-none',
        accentClass,
        className,
      )}
    >
      {isImageReady && (
        <img
          alt={`Ảnh minh họa cho ${title}`}
          className="absolute inset-0 h-full w-full object-cover"
          decoding="async"
          loading="lazy"
          onError={() => setIsImageReady(false)}
          src={imageUrl}
        />
      )}
      {isImageReady && (
        <div
          aria-hidden="true"
          className={classNames('absolute inset-0', overlayClass)}
        />
      )}
      <div
        aria-hidden="true"
        className="absolute inset-0 bg-[radial-gradient(circle_at_top,rgba(255,255,255,0.18),transparent_46%)]"
      />
      <div className="relative z-10 space-y-2">
        {subtitle && (
          <p className="font-mono text-[10px] font-bold uppercase tracking-[0.28em] opacity-75">
            {subtitle}
          </p>
        )}
        <h3 className="font-headline text-2xl font-bold leading-tight">{title}</h3>
      </div>
      <div className="relative z-10 border-t border-white/15 pt-4 text-sm opacity-90">
        {author && <p className="font-semibold">{author}</p>}
      </div>
    </div>
  )
}
