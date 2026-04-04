import { useQuery } from '@tanstack/react-query'
import { Link, useSearchParams } from 'react-router-dom'
import { booksApi, catalogApi, reviewsApi } from '../lib/api'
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
    queryFn: () => reviewsApi.list(),
  })

  const reviews = reviewsQuery.data ?? []
  const books = booksQuery.data ?? []
  const categories = categoriesQuery.data ?? []

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <div className="grid gap-8 lg:grid-cols-[1fr_auto] lg:items-end">
          <div>
            <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
              Browse
            </p>
            <h1 className="mt-4 font-headline text-5xl font-bold text-ink">
              Catalog sách
            </h1>
          </div>
          <div className="grid gap-4 sm:grid-cols-3">
            <MetricCard
              detail="Theo bộ lọc hiện tại."
              icon="menu_book"
              label="Tựa sách"
              value={String(books.length)}
            />
            <MetricCard
              detail="Lấy từ catalog-service."
              icon="category"
              label="Danh mục"
              value={String(categories.length)}
            />
            <MetricCard
              detail="Tổng lượng phản hồi công khai."
              icon="reviews"
              label="Đánh giá"
              value={String(reviews.length)}
            />
          </div>
        </div>

        <div className="mt-8 grid gap-4 lg:grid-cols-[1.3fr_repeat(3,minmax(0,1fr))]">
          <input
            className="rounded-pane border border-outline/20 bg-surface-lowest px-4 py-3 outline-none transition focus:border-walnut"
            onChange={(event) => {
              const next = new URLSearchParams(searchParams)
              next.set('q', event.target.value)
              setSearchParams(next)
            }}
            placeholder="Tìm theo tên sách hoặc tác giả..."
            value={filters.q}
          />
          <select
            className="rounded-pane border border-outline/20 bg-surface-lowest px-4 py-3 outline-none transition focus:border-walnut"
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
            className="rounded-pane border border-outline/20 bg-surface-lowest px-4 py-3 outline-none transition focus:border-walnut"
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
            className="rounded-pane border border-outline/20 bg-surface-lowest px-4 py-3 outline-none transition focus:border-walnut"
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
      </section>

      <section className="mt-12">
        <div className="mb-10">
          <AiAssistantPanel
            description="Đặt câu hỏi bằng ngôn ngữ tự nhiên để tìm sách theo mục tiêu học tập, chủ đề, hoặc nhóm độc giả. Trợ lý sẽ bám vào dữ liệu sách và review đang có trong hệ thống."
            initialQuestion={filters.q ? `Tôi đang tìm sách liên quan tới ${filters.q}. Gợi ý giúp tôi.` : ''}
            title="Khám phá catalog bằng RAG"
          />
        </div>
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
                <article
                  className="rounded-pane bg-surface-lowest p-5 shadow-panel"
                  key={book.id}
                >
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
