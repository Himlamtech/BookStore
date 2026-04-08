import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { type FormEvent, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { booksApi, cartsApi, catalogApi, recommendationsApi, reviewsApi } from '../lib/api'
import { useAuth } from '../lib/auth'
import { ApiError } from '../lib/http'
import { formatCurrency, ratingAverage } from '../lib/utils'
import { AiAssistantPanel } from '../components/ui/AiAssistantPanel'
import { BookCover } from '../components/ui/BookCover'
import { Button } from '../components/ui/Button'
import { EmptyState } from '../components/ui/EmptyState'
import { Notice } from '../components/ui/Notice'
import { Panel } from '../components/ui/Panel'
import { RecommendationShelf } from '../components/ui/RecommendationShelf'
import { StatusBadge } from '../components/ui/StatusBadge'

export function BookDetailPage() {
  const { bookId } = useParams()
  const numericBookId = Number(bookId)
  const queryClient = useQueryClient()
  const { account, token } = useAuth()
  const [quantity, setQuantity] = useState(1)
  const [rating, setRating] = useState(5)
  const [comment, setComment] = useState('')
  const [feedback, setFeedback] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [recommendationInsight, setRecommendationInsight] = useState<string | null>(null)

  const bookQuery = useQuery({
    queryKey: ['book-detail', numericBookId],
    queryFn: () => booksApi.get(numericBookId),
    enabled: Number.isFinite(numericBookId),
  })
  const reviewsQuery = useQuery({
    queryKey: ['book-reviews', numericBookId],
    queryFn: () => reviewsApi.byBook(numericBookId),
    enabled: Number.isFinite(numericBookId),
  })
  const categoriesQuery = useQuery({
    queryKey: ['book-categories'],
    queryFn: () => catalogApi.list(),
  })
  const relatedBooksQuery = useQuery({
    queryKey: ['book-related', bookQuery.data?.catalog_id],
    queryFn: () =>
      booksApi.list({
        category_id: String(bookQuery.data?.catalog_id ?? ''),
        sort: 'newest',
      }),
    enabled: !!bookQuery.data?.catalog_id,
  })
  const explainRecommendationMutation = useMutation({
    mutationFn: async () => {
      if (!token || !account?.profile_id) {
        throw new ApiError('Bạn cần đăng nhập bằng tài khoản khách hàng.', 401, null)
      }
      return recommendationsApi.explain(token, {
        customer_id: account.profile_id,
        book_id: numericBookId,
      })
    },
    onSuccess: (payload) => {
      setRecommendationInsight(payload.explanation)
    },
    onError: () => {
      setRecommendationInsight('Cuốn sách này hiện chưa nằm trong top đề xuất cá nhân của bạn.')
    },
  })

  const addToCartMutation = useMutation({
    mutationFn: async () => {
      if (!token || !account?.profile_id) {
        throw new ApiError('Bạn cần đăng nhập bằng tài khoản khách hàng.', 401, null)
      }
      const cart = await cartsApi.get(account.profile_id, token)
      return cartsApi.addItem(token, {
        cart: cart.id,
        book_id: numericBookId,
        quantity,
      })
    },
    onSuccess: async () => {
      setFeedback('Đã thêm sách vào giỏ hàng.')
      setError(null)
      await queryClient.invalidateQueries({
        queryKey: ['nav-cart', account?.profile_id],
      })
    },
    onError: (mutationError) => {
      setFeedback(null)
      setError(
        mutationError instanceof ApiError
          ? mutationError.message
          : 'Không thể thêm vào giỏ hàng.',
      )
    },
  })

  const reviewMutation = useMutation({
    mutationFn: async () => {
      if (!token) {
        throw new ApiError('Bạn cần đăng nhập để gửi đánh giá.', 401, null)
      }
      return reviewsApi.create(token, {
        book_id: numericBookId,
        rating,
        comment,
      })
    },
    onSuccess: async () => {
      setComment('')
      setRating(5)
      setFeedback('Đánh giá đã được gửi thành công.')
      setError(null)
      await queryClient.invalidateQueries({
        queryKey: ['book-reviews', numericBookId],
      })
    },
    onError: (mutationError) => {
      setFeedback(null)
      setError(
        mutationError instanceof ApiError
          ? mutationError.message
          : 'Không thể gửi đánh giá.',
      )
    },
  })

  const handleReviewSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setFeedback(null)
    setError(null)
    try {
      await reviewMutation.mutateAsync()
    } catch {
      // Error state is handled by onError to keep the UI consistent.
    }
  }

  const book = bookQuery.data
  const reviews = reviewsQuery.data ?? []
  const category = categoriesQuery.data?.find((item) => item.id === book?.catalog_id)
  const relatedBooks =
    relatedBooksQuery.data?.filter((candidate) => candidate.id !== numericBookId).slice(0, 3) ??
    []

  if (!bookId || !Number.isFinite(numericBookId)) {
    return (
      <div className="page-frame py-16">
        <EmptyState
          description="Liên kết sách không hợp lệ."
          title="Không tìm thấy mã sách"
        />
      </div>
    )
  }

  if (!book) {
    return (
      <div className="page-frame py-16">
        <EmptyState
          description="Sách này chưa sẵn sàng hoặc đã bị gỡ khỏi catalog."
          title="Không tìm thấy chi tiết sách"
        />
      </div>
    )
  }

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="grid gap-10 lg:grid-cols-[0.8fr_1.2fr]">
        <BookCover
          accent="forest"
          author={book.author}
          className="max-w-md justify-self-center"
          subtitle={category?.name || `Mã #${book.id}`}
          title={book.title}
        />
        <div className="space-y-6">
          <div>
            <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
              Book Detail
            </p>
            <h1 className="mt-4 font-headline text-5xl font-bold text-ink">{book.title}</h1>
            <p className="mt-3 text-lg text-muted">{book.author}</p>
          </div>
          <div className="flex flex-wrap items-center gap-3">
            <StatusBadge status={book.stock > 0 ? 'AVAILABLE' : 'OUT'} />
            <span className="rounded-full bg-surface-low px-3 py-1 text-sm font-semibold text-muted">
              {reviews.length} đánh giá
            </span>
            <span className="rounded-full bg-surface-low px-3 py-1 text-sm font-semibold text-muted">
              Trung bình {ratingAverage(reviews.map((review) => review.rating))} sao
            </span>
          </div>
          <div className="grid gap-4 sm:grid-cols-3">
            <Panel className="p-5">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Giá bán
              </p>
              <p className="mt-3 font-headline text-3xl font-bold text-ink">
                {formatCurrency(book.price)}
              </p>
            </Panel>
            <Panel className="p-5">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Tồn kho
              </p>
              <p className="mt-3 font-headline text-3xl font-bold text-ink">{book.stock}</p>
            </Panel>
            <Panel className="p-5">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Danh mục
              </p>
              <p className="mt-3 font-headline text-3xl font-bold text-ink">
                {category?.name || 'General'}
              </p>
            </Panel>
          </div>
          <Panel className="p-6">
            <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
              Editorial Summary
            </p>
            <p className="mt-3 text-sm leading-7 text-muted">
              {book.summary || 'Tựa sách này chưa có phần mô tả biên tập chi tiết.'}
            </p>
          </Panel>
          <div className="flex flex-wrap items-end gap-4">
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-ink">Số lượng</span>
              <input
                className="w-28 rounded-pane border border-outline/20 bg-surface-lowest px-4 py-3 outline-none transition focus:border-walnut"
                min={1}
                onChange={(event) => setQuantity(Number(event.target.value) || 1)}
                type="number"
                value={quantity}
              />
            </label>
            <Button
              disabled={book.stock <= 0 || addToCartMutation.isPending}
              onClick={() => addToCartMutation.mutate()}
            >
              {addToCartMutation.isPending ? 'Đang thêm...' : 'Thêm vào giỏ'}
            </Button>
            {!account && (
              <Link to="/customer/login">
                <Button variant="secondary">Đăng nhập để mua</Button>
              </Link>
            )}
            {account?.role === 'CUSTOMER' && (
              <Button
                disabled={explainRecommendationMutation.isPending}
                onClick={() => explainRecommendationMutation.mutate()}
                variant="secondary"
              >
                {explainRecommendationMutation.isPending
                  ? 'Đang phân tích...'
                  : 'Vì sao có thể phù hợp với tôi?'}
              </Button>
            )}
          </div>
          {recommendationInsight && (
            <Notice
              description={recommendationInsight}
              title="Phân tích từ behavior model"
              tone="success"
            />
          )}
          {feedback && (
            <Notice description={feedback} title="Thao tác thành công" tone="success" />
          )}
          {error && <Notice description={error} title="Không thể hoàn tất thao tác" tone="danger" />}
        </div>
      </section>

      <section className="mt-16 grid gap-8 lg:grid-cols-[1.15fr_0.85fr]">
        <Panel>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Reviews
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">Đánh giá độc giả</h2>
            </div>
            <span className="text-sm font-semibold text-walnut">
              {reviews.length} phản hồi
            </span>
          </div>
          <div className="mt-8 space-y-4">
            {reviews.length === 0 ? (
              <EmptyState
                description="Tựa sách này chưa có phản hồi công khai."
                title="Chưa có đánh giá nào"
              />
            ) : (
              reviews.map((review) => (
                <article className="rounded-pane bg-surface-low p-5" key={review.id}>
                  <div className="flex items-center justify-between gap-4">
                    <p className="font-semibold text-ink">Khách hàng #{review.customer_id}</p>
                    <span className="text-sm font-bold text-walnut">{review.rating}/5</span>
                  </div>
                  <p className="mt-3 text-sm leading-7 text-muted">{review.comment}</p>
                </article>
              ))
            )}
          </div>
        </Panel>

        <div className="space-y-8">
          <AiAssistantPanel
            bookId={numericBookId}
            description="Trợ lý này dùng dữ liệu catalog, review và tóm tắt của chính bookstore để giải thích nội dung, đối tượng phù hợp, và vị trí của cuốn sách trong toàn catalog."
            initialQuestion={`Cuốn ${book.title} phù hợp với ai và có điểm mạnh gì?`}
            title="Hỏi AI về cuốn sách này"
          />
          <Panel>
            <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
              Review
            </p>
            <h2 className="mt-2 font-headline text-3xl font-bold text-ink">Viết đánh giá</h2>
            <form className="mt-6 space-y-4" onSubmit={handleReviewSubmit}>
              <label className="block">
                <span className="mb-2 block text-sm font-semibold text-ink">Điểm</span>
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
                <span className="mb-2 block text-sm font-semibold text-ink">Nhận xét</span>
                <textarea
                  className="min-h-32 w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                  onChange={(event) => setComment(event.target.value)}
                  placeholder="Cảm nhận của bạn về cuốn sách này..."
                  required
                  value={comment}
                />
              </label>
              <Button
                className="w-full"
                disabled={reviewMutation.isPending || account?.role !== 'CUSTOMER'}
                type="submit"
              >
                {reviewMutation.isPending ? 'Đang gửi...' : 'Gửi đánh giá'}
              </Button>
            </form>
          </Panel>

          {relatedBooks.length > 0 && (
            <Panel>
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                    Related
                  </p>
                  <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                    Cùng danh mục
                  </h2>
                </div>
                <Link className="text-sm font-bold text-walnut" to="/books">
                  Quay lại catalog
                </Link>
              </div>
              <div className="mt-6 grid gap-4">
                {relatedBooks.map((candidate, index) => (
                  <Link className="block" key={candidate.id} to={`/books/${candidate.id}`}>
                    <BookCover
                      accent={index === 0 ? 'amber' : 'walnut'}
                      author={candidate.author}
                      className="aspect-[4/3]"
                      subtitle={candidate.summary || candidate.author}
                      title={candidate.title}
                    />
                  </Link>
                ))}
              </div>
            </Panel>
          )}
        </div>
      </section>

      <section className="mt-12">
        <RecommendationShelf
          customerId={account?.role === 'CUSTOMER' ? account.profile_id ?? undefined : undefined}
          excludeBookIds={[numericBookId]}
          placement="detail"
          token={token}
        />
      </section>
    </div>
  )
}
