import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router-dom'
import { booksApi, catalogApi, reviewsApi } from '../lib/api'
import { ApiError } from '../lib/http'
import { AiAssistantPanel } from '../components/ui/AiAssistantPanel'
import { BookCover } from '../components/ui/BookCover'
import { EmptyState } from '../components/ui/EmptyState'
import { MetricCard } from '../components/ui/MetricCard'
import { StatusBadge } from '../components/ui/StatusBadge'
import { formatCurrency, ratingAverage } from '../lib/utils'

export function BrowsePage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const filters = {
    q: searchParams.get('q') || '',
    category_id: searchParams.get('category_id') || '',
    stock: searchParams.get('stock') || '',
    sort: searchParams.get('sort') || 'newest',
  }

  const booksQuery = useQuery({
    queryKey: ['browse-books', filters],
    queryFn: () => booksApi.list(filters),
  })
  const categoriesQuery = useQuery({
    queryKey: ['browse-categories'],
    queryFn: () => catalogApi.list(),
  })
  const reviewsQuery = useQuery({
    queryKey: ['browse-reviews'],
    queryFn: async () => {
      try {
        return await reviewsApi.list()
      } catch (error) {
        if (error instanceof ApiError && error.status === 401) {
          return []
        }
        throw error
      }
    },
  })

  const reviews = reviewsQuery.data ?? []
  const books = booksQuery.data ?? []
  const categories = categoriesQuery.data ?? []
  const topReviewedBooks = [...books]
    .map((book) => ({
      book,
      reviewCount: reviews.filter((review) => review.book_id === book.id).length,
    }))
    .sort((left, right) => right.reviewCount - left.reviewCount)
    .slice(0, 3)

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="warm-panel rounded-pane p-8 md:p-10">
        <div className="grid gap-8 lg:grid-cols-[1fr_auto] lg:items-start">
          <div className="max-w-3xl">
            <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
              Browse
            </p>
            <h1 className="mt-4 font-headline text-5xl font-bold text-ink">
              Catalog sách
            </h1>
            <p className="mt-4 max-w-2xl text-base leading-8 text-muted">
              Sách và bộ lọc phải là trọng tâm. Trợ lý AI chỉ đứng cạnh để hỗ trợ khi người
              dùng cần hỏi sâu hơn, thay vì chiếm nguyên một dải nội dung lớn.
            </p>
          </div>
          <div className="grid gap-4 sm:grid-cols-3">
            <MetricCard
              icon="menu_book"
              label="Tựa sách"
              value={String(books.length)}
            />
            <MetricCard
              icon="category"
              label="Danh mục"
              value={String(categories.length)}
            />
            <MetricCard
              icon="reviews"
              label="Đánh giá"
              value={String(reviews.length)}
            />
          </div>
        </div>

        <div className="mt-8 grid gap-6 lg:grid-cols-[1.2fr_0.8fr]">
          <div className="rounded-pane bg-surface-lowest p-5">
            <div className="grid gap-4 lg:grid-cols-[1.3fr_repeat(3,minmax(0,1fr))]">
              <input
                className="rounded-pane border border-outline/20 bg-porcelain px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) => {
                  const next = new URLSearchParams(searchParams)
                  next.set('q', event.target.value)
                  setSearchParams(next)
                }}
                placeholder="Tìm theo tên sách hoặc tác giả..."
                value={filters.q}
              />
              <select
                className="rounded-pane border border-outline/20 bg-porcelain px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) => {
                  const next = new URLSearchParams(searchParams)
                  if (event.target.value) {
                    next.set('category_id', event.target.value)
                  } else {
                    next.delete('category_id')
                  }
                  setSearchParams(next)
                }}
                value={filters.category_id}
              >
                <option value="">Tất cả danh mục</option>
                {categories.map((category) => (
                  <option key={category.id} value={category.id}>
                    {category.name}
                  </option>
                ))}
              </select>
              <select
                className="rounded-pane border border-outline/20 bg-porcelain px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) => {
                  const next = new URLSearchParams(searchParams)
                  if (event.target.value) {
                    next.set('stock', event.target.value)
                  } else {
                    next.delete('stock')
                  }
                  setSearchParams(next)
                }}
                value={filters.stock}
              >
                <option value="">Mọi trạng thái kho</option>
                <option value="in">Còn hàng</option>
                <option value="out">Hết hàng</option>
              </select>
              <select
                className="rounded-pane border border-outline/20 bg-porcelain px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) => {
                  const next = new URLSearchParams(searchParams)
                  next.set('sort', event.target.value)
                  setSearchParams(next)
                }}
                value={filters.sort}
              >
                <option value="newest">Mới nhất</option>
                <option value="price-asc">Giá tăng dần</option>
                <option value="price-desc">Giá giảm dần</option>
                <option value="title-asc">Tên A-Z</option>
                <option value="stock-desc">Tồn kho cao nhất</option>
              </select>
            </div>

            {topReviewedBooks.length > 0 && (
              <div className="mt-5 flex flex-wrap gap-3">
                {topReviewedBooks.map(({ book, reviewCount }) => (
                  <Link
                    className="rounded-full border border-outline/15 bg-surface px-4 py-2 text-sm font-semibold text-muted transition hover:border-walnut/30 hover:text-walnut"
                    key={book.id}
                    to={`/books/${book.id}`}
                  >
                    {book.title} · {reviewCount} review
                  </Link>
                ))}
              </div>
            )}
          </div>

          <AiAssistantPanel
            compact
            description="Hỏi khi bạn muốn hệ thống gom nhanh vài lựa chọn phù hợp theo mục tiêu học tập hoặc sở thích đọc."
            initialQuestion={filters.q ? `Tôi đang tìm sách liên quan tới ${filters.q}. Gợi ý giúp tôi.` : ''}
            title="Trợ lý gợi ý thông minh"
          />
        </div>
      </section>

      <section className="mt-12">
        {books.length === 0 ? (
          <EmptyState
            description="Thử điều chỉnh từ khóa hoặc bỏ bớt bộ lọc để mở rộng kết quả."
            title="Không tìm thấy tựa sách phù hợp"
          />
        ) : (
          <div className="grid gap-8 md:grid-cols-2 xl:grid-cols-3">
            {books.map((book, index) => {
              const bookReviews = reviews.filter((review) => review.book_id === book.id)
              const category = categories.find((item) => item.id === book.catalog_id)

              return (
                <article className="warm-panel rounded-pane p-5" key={book.id}>
                  <Link to={`/books/${book.id}`}>
                    <BookCover
                      accent={index % 3 === 1 ? 'forest' : index % 3 === 2 ? 'amber' : 'walnut'}
                      author={book.author}
                      subtitle={category?.name || 'General'}
                      title={book.title}
                    />
                  </Link>
                  <div className="mt-5 flex items-start justify-between gap-4">
                    <div>
                      <p className="font-headline text-2xl font-bold text-ink">{book.title}</p>
                      <p className="mt-1 text-sm text-muted">{book.author}</p>
                      <p className="mt-3 text-sm leading-6 text-muted">
                        {book.summary || 'Chưa có tóm tắt biên tập cho tựa sách này.'}
                      </p>
                    </div>
                    <StatusBadge status={book.stock > 0 ? 'AVAILABLE' : 'OUT'} />
                  </div>
                  <div className="mt-5 flex items-center justify-between border-t border-outline/10 pt-4 text-sm text-muted">
                    <span>{bookReviews.length} đánh giá</span>
                    <span>{ratingAverage(bookReviews.map((review) => review.rating))} sao</span>
                  </div>
                  <div className="mt-2 flex items-center justify-between text-sm">
                    <span className="font-bold text-walnut">{formatCurrency(book.price)}</span>
                    <span className="text-muted">Kho: {book.stock}</span>
                  </div>
                </article>
              )
            })}
          </div>
        )}
      </section>
    </div>
  )
}
