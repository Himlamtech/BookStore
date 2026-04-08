import { useQuery } from '@tanstack/react-query'
import type { ReactNode } from 'react'
import { Link } from 'react-router-dom'
import { booksApi, recommendationsApi } from '../../lib/api'
import { classNames } from '../../lib/utils'
import { BookCover } from './BookCover'
import { EmptyState } from './EmptyState'
import { Panel } from './Panel'

type RecommendationPlacement = 'home' | 'detail' | 'cart' | 'orders' | 'reviews'

const placementCopy: Record<
  RecommendationPlacement,
  {
    eyebrow: string
    title: string
    emptyTitle: string
    emptyDescription: string
    unauthenticatedTitle: string
    unauthenticatedDescription: string
  }
> = {
  home: {
    eyebrow: 'Featured',
    title: 'Gợi ý dành riêng cho bạn',
    emptyTitle: 'Chưa có gợi ý cá nhân hóa',
    emptyDescription: 'Hệ gợi ý sẽ mạnh dần khi bạn mua và đánh giá nhiều hơn.',
    unauthenticatedTitle: 'Đăng nhập để xem gợi ý',
    unauthenticatedDescription: 'Hệ thống cần hồ sơ đọc của bạn để cá nhân hóa đề xuất.',
  },
  detail: {
    eyebrow: 'You May Also Like',
    title: 'Có thể bạn sẽ thích',
    emptyTitle: 'Chưa có gợi ý phù hợp',
    emptyDescription: 'Hãy mua hoặc đánh giá thêm để hệ thống hiểu gu đọc của bạn rõ hơn.',
    unauthenticatedTitle: 'Đăng nhập để xem gợi ý cá nhân hóa',
    unauthenticatedDescription:
      'Khối này sẽ hiển thị các sách phù hợp với hồ sơ hành vi của bạn.',
  },
  cart: {
    eyebrow: 'Basket Boost',
    title: 'Gợi ý mua kèm trước khi checkout',
    emptyTitle: 'Chưa có gợi ý mua kèm',
    emptyDescription: 'Khi có thêm tín hiệu đọc, hệ thống sẽ gợi ý các tựa sách phù hợp hơn.',
    unauthenticatedTitle: 'Đăng nhập để xem gợi ý mua kèm',
    unauthenticatedDescription: 'Recommendation cá nhân hóa chỉ xuất hiện khi có hồ sơ khách hàng.',
  },
  orders: {
    eyebrow: 'Next Read',
    title: 'Tiếp tục bộ sưu tập của bạn',
    emptyTitle: 'Chưa có gợi ý tiếp theo',
    emptyDescription: 'Sau vài lượt mua hoặc review, hệ thống sẽ đề xuất sách kế tiếp.',
    unauthenticatedTitle: 'Đăng nhập để xem gợi ý tiếp theo',
    unauthenticatedDescription: 'Lịch sử mua hàng của bạn sẽ được dùng để đề xuất sách phù hợp.',
  },
  reviews: {
    eyebrow: 'Recommended',
    title: 'Sách đề xuất tiếp theo',
    emptyTitle: 'Chưa có gợi ý cá nhân hóa',
    emptyDescription: 'Hệ gợi ý sẽ mạnh dần khi bạn mua và đánh giá nhiều hơn.',
    unauthenticatedTitle: 'Đăng nhập để xem gợi ý',
    unauthenticatedDescription: 'Recommendation cá nhân hóa cần tài khoản khách hàng.',
  },
}

export function RecommendationShelf({
  placement,
  customerId,
  token,
  limit = 4,
  excludeBookIds = [],
  className,
  title,
  eyebrow,
  action,
}: {
  placement: RecommendationPlacement
  customerId?: number
  token?: string | null
  limit?: number
  excludeBookIds?: number[]
  className?: string
  title?: string
  eyebrow?: string
  action?: ReactNode
}) {
  const copy = placementCopy[placement]
  const hasRecommendationAccess = !!token && !!customerId
  const excluded = new Set(excludeBookIds)

  const recommendationsQuery = useQuery({
    queryKey: ['recommendation-shelf', placement, customerId],
    queryFn: () => recommendationsApi.get(customerId!, token!),
    enabled: hasRecommendationAccess,
  })
  const booksQuery = useQuery({
    queryKey: ['recommendation-shelf-books'],
    queryFn: () => booksApi.list({ sort: 'newest' }),
    enabled: hasRecommendationAccess,
  })

  const books = booksQuery.data ?? []
  const booksById = Object.fromEntries(books.map((book) => [book.id, book]))
  const recommendedBooks =
    recommendationsQuery.data?.recommended_book_ids
      .filter((bookId) => !excluded.has(bookId))
      .map((bookId) => booksById[bookId])
      .filter(Boolean)
      .slice(0, limit) ?? []

  return (
    <Panel className={className}>
      <div className="flex items-center justify-between gap-4">
        <div>
          <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
            {eyebrow || copy.eyebrow}
          </p>
          <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
            {title || copy.title}
          </h2>
        </div>
        {action}
      </div>

      {!hasRecommendationAccess ? (
        <div className="mt-8">
          <EmptyState
            description={copy.unauthenticatedDescription}
            title={copy.unauthenticatedTitle}
          />
        </div>
      ) : recommendationsQuery.isLoading || booksQuery.isLoading ? (
        <div className="mt-8 grid gap-5 sm:grid-cols-2 xl:grid-cols-4">
          {Array.from({ length: Math.min(limit, 4) }).map((_, index) => (
            <div className="animate-pulse space-y-3" key={index}>
              <div className="aspect-[3/4] rounded-pane bg-surface-low" />
              <div className="rounded-pane bg-background p-4">
                <div className="h-3 w-24 rounded bg-surface-low" />
                <div className="mt-3 h-3 w-full rounded bg-surface-low" />
                <div className="mt-2 h-3 w-5/6 rounded bg-surface-low" />
              </div>
            </div>
          ))}
        </div>
      ) : recommendedBooks.length === 0 ? (
        <div className="mt-8">
          <EmptyState
            description={copy.emptyDescription}
            title={copy.emptyTitle}
          />
        </div>
      ) : (
        <div className={classNames('mt-8 grid gap-5 sm:grid-cols-2', limit > 2 && 'xl:grid-cols-4')}>
          {recommendedBooks.map((book, index) => (
            <div className="space-y-3" key={book.id}>
              <Link to={`/books/${book.id}`}>
                <BookCover
                  accent={index % 3 === 1 ? 'forest' : index % 3 === 2 ? 'amber' : 'walnut'}
                  author={book.author}
                  subtitle={`Kho ${book.stock}`}
                  title={book.title}
                />
              </Link>
              <div className="rounded-pane bg-surface-low p-4">
                <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                  Recommendation Reason
                </p>
                <p className="mt-2 text-sm leading-6 text-muted">
                  {recommendationsQuery.data?.recommendations.find(
                    (item) => item.book_id === book.id,
                  )?.reason || 'Gợi ý dựa trên hồ sơ đọc và tín hiệu hành vi gần đây.'}
                </p>
              </div>
            </div>
          ))}
        </div>
      )}

      {hasRecommendationAccess && recommendationsQuery.data?.profile_summary && recommendedBooks.length > 0 && (
        <div className="mt-6 rounded-pane bg-background px-5 py-4">
          <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
            AI Taste Profile
          </p>
          <p className="mt-2 text-sm leading-6 text-muted">
            {recommendationsQuery.data.profile_summary}
          </p>
        </div>
      )}
    </Panel>
  )
}
