import { useMutation, useQueries, useQuery, useQueryClient } from '@tanstack/react-query'
import { type FormEvent, useEffect, useState } from 'react'
import { booksApi, ordersApi, recommendationsApi, reviewsApi, shipmentsApi } from '../lib/api'
import { useAuth } from '../lib/auth'
import { ApiError } from '../lib/http'
import { BookCover } from '../components/ui/BookCover'
import { Button } from '../components/ui/Button'
import { EmptyState } from '../components/ui/EmptyState'
import { Notice } from '../components/ui/Notice'
import { Panel } from '../components/ui/Panel'
import { formatDateTime } from '../lib/utils'

export function ReviewsPage() {
  const queryClient = useQueryClient()
  const { account, token } = useAuth()
  const customerId = account?.profile_id ?? 0
  const [selectedBookId, setSelectedBookId] = useState<number>(0)
  const [rating, setRating] = useState(5)
  const [comment, setComment] = useState('')
  const [error, setError] = useState<string | null>(null)

  const reviewsQuery = useQuery({
    queryKey: ['customer-reviews', customerId],
    queryFn: () => reviewsApi.byCustomer(customerId, token!),
    enabled: !!token && !!customerId,
  })
  const recommendationsQuery = useQuery({
    queryKey: ['customer-recommendations', customerId],
    queryFn: () => recommendationsApi.get(customerId, token!),
    enabled: !!token && !!customerId,
  })
  const ordersQuery = useQuery({
    queryKey: ['customer-orders'],
    queryFn: () => ordersApi.list(token!),
    enabled: !!token,
  })
  const booksQuery = useQuery({
    queryKey: ['review-books'],
    queryFn: () => booksApi.list(),
  })

  const shipmentQueries = useQueries({
    queries: (ordersQuery.data ?? []).map((order) => ({
      queryKey: ['review-order-shipments', order.id],
      queryFn: () => shipmentsApi.byOrder(token!, order.id),
      enabled: !!token,
    })),
  })

  const books = booksQuery.data ?? []
  const booksById = Object.fromEntries(books.map((book) => [book.id, book]))
  const reviews = reviewsQuery.data ?? []
  const reviewedIds = new Set(reviews.map((review) => review.book_id))
  const deliveredBookIds = new Set<number>()

  ;(ordersQuery.data ?? []).forEach((order, index) => {
    const shipments = shipmentQueries[index]?.data ?? []
    if (shipments.some((shipment) => shipment.status === 'DELIVERED')) {
      order.items.forEach((item) => deliveredBookIds.add(item.book_id))
    }
  })

  const eligibleBooks = Array.from(deliveredBookIds)
    .filter((bookId) => !reviewedIds.has(bookId))
    .map((bookId) => booksById[bookId])
    .filter(Boolean)
  const recommendedBooks =
    recommendationsQuery.data?.recommended_book_ids
      .map((id) => booksById[id])
      .filter(Boolean)
      .slice(0, 4) ?? []

  useEffect(() => {
    if (!selectedBookId && eligibleBooks[0]) {
      setSelectedBookId(eligibleBooks[0].id)
    }
  }, [eligibleBooks, selectedBookId])

  const createReviewMutation = useMutation({
    mutationFn: () =>
      reviewsApi.create(token!, {
        book_id: selectedBookId,
        rating,
        comment,
      }),
    onSuccess: async () => {
      setComment('')
      setRating(5)
      setError(null)
      await queryClient.invalidateQueries({ queryKey: ['customer-reviews', customerId] })
    },
    onError: (mutationError) => {
      setError(
        mutationError instanceof ApiError
          ? mutationError.message
          : 'Không thể tạo đánh giá.',
      )
    },
  })

  const deleteReviewMutation = useMutation({
    mutationFn: (reviewId: number) => reviewsApi.delete(token!, reviewId),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['customer-reviews', customerId] })
    },
  })

  const handleCreateReview = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    await createReviewMutation.mutateAsync()
  }

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
          Reviews
        </p>
        <h1 className="mt-4 font-headline text-5xl font-bold text-ink">
          Trung tâm phản hồi và đề xuất
        </h1>
      </section>

      <section className="mt-12 grid gap-8 lg:grid-cols-[0.95fr_1.05fr]">
        <div className="space-y-8">
          <Panel>
            <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
              Review
            </p>
            <h2 className="mt-2 font-headline text-3xl font-bold text-ink">Viết phản hồi mới</h2>
            <form className="mt-6 space-y-4" onSubmit={handleCreateReview}>
              <label className="block">
                <span className="mb-2 block text-sm font-semibold text-ink">Chọn sách đã giao</span>
                <select
                  className="w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                  onChange={(event) => setSelectedBookId(Number(event.target.value))}
                  required
                  value={selectedBookId || ''}
                >
                  <option value="" disabled>
                    Chọn một tựa sách
                  </option>
                  {eligibleBooks.map((book) => (
                    <option key={book.id} value={book.id}>
                      {book.title}
                    </option>
                  ))}
                </select>
              </label>
              <label className="block">
                <span className="mb-2 block text-sm font-semibold text-ink">Điểm số</span>
                <select
                  className="w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                  onChange={(event) => setRating(Number(event.target.value))}
                  value={rating}
                >
                  {[5, 4, 3, 2, 1].map((value) => (
                    <option key={value} value={value}>
                      {value} sao
                    </option>
                  ))}
                </select>
              </label>
              <label className="block">
                <span className="mb-2 block text-sm font-semibold text-ink">Nội dung đánh giá</span>
                <textarea
                  className="min-h-32 w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                  onChange={(event) => setComment(event.target.value)}
                  required
                  value={comment}
                />
              </label>
              {eligibleBooks.length === 0 && (
                <Notice
                  description="Bạn chỉ có thể đánh giá những sách đã nằm trong đơn giao thành công và chưa được review trước đó."
                  title="Chưa có sách nào đủ điều kiện"
                  tone="warning"
                />
              )}
              {error && <Notice description={error} title="Không thể tạo đánh giá" tone="danger" />}
              <Button
                className="w-full"
                disabled={!eligibleBooks.length || createReviewMutation.isPending}
                type="submit"
              >
                {createReviewMutation.isPending ? 'Đang gửi...' : 'Gửi phản hồi'}
              </Button>
            </form>
          </Panel>

          <Panel>
            <div className="flex items-center justify-between">
              <div>
                <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                  Archive
                </p>
                <h2 className="mt-2 font-headline text-3xl font-bold text-ink">Đánh giá của bạn</h2>
              </div>
              <span className="text-sm font-semibold text-muted">{reviews.length} mục</span>
            </div>
            <div className="mt-8 space-y-4">
              {reviews.map((review) => {
                const book = booksById[review.book_id]
                return (
                  <article className="rounded-pane bg-surface-low p-5" key={review.id}>
                    <div className="flex flex-col gap-4 md:flex-row md:items-start md:justify-between">
                      <div>
                        <p className="font-headline text-2xl font-bold text-ink">
                          {book?.title || `Sách #${review.book_id}`}
                        </p>
                        <p className="mt-1 text-sm text-muted">
                          {formatDateTime(review.created_at)} · {review.rating}/5 sao
                        </p>
                        <p className="mt-3 text-sm leading-7 text-muted">{review.comment}</p>
                      </div>
                      <Button
                        disabled={deleteReviewMutation.isPending}
                        onClick={() => deleteReviewMutation.mutate(review.id)}
                        variant="danger"
                      >
                        Xóa
                      </Button>
                    </div>
                  </article>
                )
              })}
              {reviews.length === 0 && (
                <EmptyState
                  description="Sau khi gửi phản hồi đầu tiên, toàn bộ lịch sử review sẽ xuất hiện tại đây."
                  title="Chưa có đánh giá nào"
                />
              )}
            </div>
          </Panel>
        </div>

        <Panel>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Recommended
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                Sách đề xuất tiếp theo
              </h2>
            </div>
          </div>
          <div className="mt-8 grid gap-5 sm:grid-cols-2">
            {recommendedBooks.map((book, index) => (
              <div className="space-y-3" key={book.id}>
                <BookCover
                  accent={index % 2 === 0 ? 'forest' : 'amber'}
                  author={book.author}
                  subtitle={`Mã #${book.id}`}
                  title={book.title}
                />
                <div className="rounded-pane bg-background p-4">
                  <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                    Recommendation Reason
                  </p>
                  <p className="mt-2 text-sm leading-6 text-muted">
                    {recommendationsQuery.data?.recommendations.find(
                      (item) => item.book_id === book.id,
                    )?.reason || 'Gợi ý dựa trên dữ liệu đọc và review của bạn.'}
                  </p>
                </div>
              </div>
            ))}
            {recommendedBooks.length === 0 && (
              <EmptyState
                description="Hệ gợi ý sẽ mạnh dần khi bạn mua và đánh giá nhiều hơn."
                title="Chưa có gợi ý cá nhân hóa"
              />
            )}
          </div>
        </Panel>
      </section>
    </div>
  )
}
