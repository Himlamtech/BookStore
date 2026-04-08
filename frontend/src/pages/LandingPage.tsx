import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import {
  booksApi,
  catalogApi,
  ordersApi,
  paymentsApi,
  reviewsApi,
  shipmentsApi,
} from '../lib/api'
import { ApiError } from '../lib/http'
import { roleHome, useAuth } from '../lib/auth'
import {
  formatCurrency,
  latestPaymentStatus,
  latestShipmentStatus,
  orderTotal,
  paymentForOrder,
  shipmentForOrder,
} from '../lib/utils'
import { BookCover } from '../components/ui/BookCover'
import { Button } from '../components/ui/Button'
import { MetricCard } from '../components/ui/MetricCard'
import { Notice } from '../components/ui/Notice'
import { StatusBadge } from '../components/ui/StatusBadge'

export function LandingPage() {
  const { account, token } = useAuth()
  const isOperationsEnabled = !!token && ['STAFF', 'MANAGER'].includes(account?.role ?? '')

  const booksQuery = useQuery({
    queryKey: ['landing-books'],
    queryFn: () => booksApi.list({ sort: 'newest' }),
  })
  const categoriesQuery = useQuery({
    queryKey: ['landing-categories'],
    queryFn: () => catalogApi.list(),
  })
  const reviewsQuery = useQuery({
    queryKey: ['landing-reviews'],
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
  const ordersQuery = useQuery({
    queryKey: ['landing-orders', account?.role],
    queryFn: () => ordersApi.list(token!),
    enabled: isOperationsEnabled,
  })
  const paymentsQuery = useQuery({
    queryKey: ['landing-payments', account?.role],
    queryFn: () => paymentsApi.list(token!),
    enabled: isOperationsEnabled && account?.role === 'MANAGER',
  })
  const shipmentsQuery = useQuery({
    queryKey: ['landing-shipments', account?.role],
    queryFn: () => shipmentsApi.list(token!),
    enabled: isOperationsEnabled,
  })

  const books = booksQuery.data ?? []
  const categories = categoriesQuery.data ?? []
  const reviews = reviewsQuery.data ?? []

  const rankedBooks = [...books]
    .map((book) => {
      const bookReviews = reviews.filter((review) => review.book_id === book.id)
      const reviewCount = bookReviews.length
      const averageRating =
        reviewCount === 0
          ? 0
          : bookReviews.reduce((total, review) => total + review.rating, 0) / reviewCount

      return {
        book,
        reviewCount,
        averageRating,
      }
    })
    .sort((left, right) => {
      if (right.reviewCount !== left.reviewCount) {
        return right.reviewCount - left.reviewCount
      }
      if (right.averageRating !== left.averageRating) {
        return right.averageRating - left.averageRating
      }
      return right.book.id - left.book.id
    })

  const recommendedBooks = rankedBooks.slice(0, 4)
  const spotlightBook = recommendedBooks[0]?.book ?? books[0]
  const operations =
    ordersQuery.data?.slice(0, 5).map((order) => ({
      order,
      paymentStatus: latestPaymentStatus(paymentForOrder(paymentsQuery.data ?? [], order.id)),
      shipmentStatus: latestShipmentStatus(shipmentForOrder(shipmentsQuery.data ?? [], order.id)),
    })) ?? []

  const customerCta = account ? roleHome(account.role) : '/customer/login'

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="hero-halo overflow-hidden rounded-pane px-6 py-8 shadow-panel md:px-10 md:py-10">
        <div className="grid gap-8 lg:grid-cols-[1.2fr_0.8fr] lg:items-center">
          <div className="max-w-3xl space-y-6">
            <div className="space-y-4">
              <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
                Modern Curator Books
              </p>
              <h1 className="editorial-title max-w-3xl text-5xl leading-none md:text-7xl">
                Chọn vài cuốn thật đáng đọc, rồi để không gian mua sách dẫn đường.
              </h1>
              <p className="max-w-2xl text-base leading-8 text-muted md:text-lg">
                Landing page nên giống một hiệu sách đang mở cửa: có sách được gợi ý,
                lối vào rõ ràng, và chỉ giữ cổng nội bộ ở vị trí phụ trợ.
              </p>
            </div>

            <div className="grid gap-4 sm:grid-cols-3">
              <MetricCard
                eyebrow="Catalog"
                icon="menu_book"
                label="Tựa sách"
                value={String(books.length)}
              />
              <MetricCard
                eyebrow="Collections"
                icon="category"
                label="Danh mục"
                value={String(categories.length)}
              />
              <MetricCard
                eyebrow="Social proof"
                icon="reviews"
                label="Đánh giá"
                value={String(reviews.length)}
              />
            </div>

            <div className="flex flex-wrap gap-3">
              <Link to={customerCta}>
                <Button>{account ? 'Mở không gian của tôi' : 'Bắt đầu mua sách'}</Button>
              </Link>
              <Link to="/books">
                <Button variant="secondary">Xem sách được gợi ý</Button>
              </Link>
              {!account && (
                <Link to="/customer/register">
                  <Button variant="ghost">Tạo tài khoản khách hàng</Button>
                </Link>
              )}
            </div>

            <div className="rounded-pane border border-outline/10 bg-surface-lowest/80 p-5">
              <div className="flex flex-wrap items-center justify-between gap-4">
                <div>
                  <p className="text-[10px] font-bold uppercase tracking-[0.26em] text-muted">
                    Cổng nội bộ
                  </p>
                  <p className="mt-2 text-sm leading-6 text-muted">
                    Staff và manager vẫn có lối vào riêng, nhưng không chiếm vai trò chính
                    trên welcome page.
                  </p>
                </div>
                <div className="flex flex-wrap gap-3">
                  <Link to="/admin/login">
                    <Button variant="secondary">Đăng nhập staff</Button>
                  </Link>
                  <Link to="/admin/login">
                    <Button variant="ghost">Đăng nhập manager</Button>
                  </Link>
                </div>
              </div>
            </div>
          </div>

          <div className="warm-panel rounded-pane p-5 md:p-6">
            <div className="flex items-center justify-between gap-4">
              <div>
                <p className="text-[10px] font-bold uppercase tracking-[0.26em] text-muted">
                  Recommended now
                </p>
                <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                  Kệ gợi ý hôm nay
                </h2>
              </div>
              <Link className="text-sm font-bold text-walnut" to="/books">
                Xem catalog
              </Link>
            </div>

            {spotlightBook ? (
              <div className="mt-6 space-y-5">
                <Link className="block" to={`/books/${spotlightBook.id}`}>
                  <BookCover
                    accent="walnut"
                    author={spotlightBook.author}
                    className="max-h-[420px]"
                    subtitle="Biên tập viên đề xuất"
                    title={spotlightBook.title}
                  />
                </Link>
                <div className="grid gap-3 sm:grid-cols-3">
                  {recommendedBooks.slice(1, 4).map(({ book }, index) => (
                    <Link key={book.id} to={`/books/${book.id}`}>
                      <BookCover
                        accent={index === 1 ? 'amber' : 'forest'}
                        author={book.author}
                        className="aspect-[4/5] min-h-[220px]"
                        subtitle={`Mã #${book.id}`}
                        title={book.title}
                      />
                    </Link>
                  ))}
                </div>
              </div>
            ) : (
              <Notice
                className="mt-6"
                description="Khi dữ liệu sách sẵn sàng, phần gợi ý sẽ xuất hiện tại đây."
                title="Chưa có sách để giới thiệu"
              />
            )}
          </div>
        </div>
      </section>

      <section className="mt-14">
        <div className="flex flex-wrap items-center justify-between gap-4">
          <div>
            <p className="text-[10px] font-bold uppercase tracking-[0.26em] text-muted">
              Curated picks
            </p>
            <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
              Những đầu sách nên xuất hiện ngay từ cửa vào
            </h2>
          </div>
          <Link className="text-sm font-bold text-walnut" to="/books">
            Mở toàn bộ catalog
          </Link>
        </div>

        {recommendedBooks.length === 0 ? (
          <Notice
            className="mt-6"
            description="Hệ thống chưa có đủ dữ liệu sách và review để dựng kệ gợi ý."
            title="Chưa có đề xuất nổi bật"
          />
        ) : (
          <div className="mt-8 grid gap-6 md:grid-cols-2 xl:grid-cols-4">
            {recommendedBooks.map(({ book, reviewCount, averageRating }, index) => (
              <article className="warm-panel rounded-pane p-4" key={book.id}>
                <Link to={`/books/${book.id}`}>
                  <BookCover
                    accent={index % 3 === 1 ? 'forest' : index % 3 === 2 ? 'amber' : 'walnut'}
                    author={book.author}
                    className="aspect-[4/5]"
                    subtitle={`${reviewCount} review`}
                    title={book.title}
                  />
                </Link>
                <div className="mt-4 space-y-2">
                  <p className="text-sm text-muted">{book.author}</p>
                  <div className="flex items-center justify-between text-sm text-muted">
                    <span>{averageRating.toFixed(1)} sao</span>
                    <span>{formatCurrency(book.price)}</span>
                  </div>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>

      <section className="mt-16 grid gap-8 lg:grid-cols-[0.9fr_1.1fr]">
        <div className="warm-panel rounded-pane p-8">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.26em] text-muted">
                Reading cues
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                Tín hiệu nhanh trước khi mua
              </h2>
            </div>
          </div>
          <div className="mt-6 grid gap-4">
            <div className="rounded-pane bg-surface-lowest p-5">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Vibe
              </p>
              <p className="mt-3 text-sm leading-7 text-muted">
                Ưu tiên sách có review tốt, tồn kho còn, và tiêu đề đủ rõ để người dùng
                chốt nhanh từ landing thay vì phải tự lần mò nhiều tầng.
              </p>
            </div>
            <div className="rounded-pane bg-surface-lowest p-5">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Browse next
              </p>
              <p className="mt-3 text-sm leading-7 text-muted">
                Catalog giữ vai trò khám phá sâu. AI chỉ nên hỗ trợ quyết định sau khi người
                dùng đã thấy được sách và filter trước.
              </p>
            </div>
          </div>
        </div>

        <div className="rounded-pane bg-surface-low p-8 shadow-panel">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-[10px] font-bold uppercase tracking-[0.26em] text-muted">
                Snapshot vận hành
              </p>
              <h2 className="mt-2 font-headline text-3xl font-bold text-ink">
                Order flow
              </h2>
            </div>
            {isOperationsEnabled && (
              <span className="rounded-full bg-walnut/10 px-3 py-1 font-mono text-[10px] font-bold uppercase tracking-[0.2em] text-walnut">
                Live
              </span>
            )}
          </div>

          {!isOperationsEnabled ? (
            <Notice
              action={
                <Link to="/admin/login">
                  <Button variant="secondary">Đăng nhập admin để xem</Button>
                </Link>
              }
              className="mt-8"
              description="Chỉ dành cho staff và manager."
              title="Order flow riêng cho Admin."
            />
          ) : operations.length === 0 ? (
            <Notice
              className="mt-8"
              description="Dữ liệu sẽ xuất hiện khi có đơn mới."
              title="Chưa có giao dịch."
            />
          ) : (
            <div className="mt-8 overflow-hidden rounded-pane border border-outline/10 bg-surface-lowest">
              <table className="min-w-full text-left text-sm">
                <thead className="bg-surface-low text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                  <tr>
                    <th className="px-4 py-3">Đơn</th>
                    <th className="px-4 py-3">Giá trị</th>
                    <th className="px-4 py-3">Thanh toán</th>
                    <th className="px-4 py-3">Vận chuyển</th>
                  </tr>
                </thead>
                <tbody>
                  {operations.map(({ order, paymentStatus, shipmentStatus }) => (
                    <tr className="border-t border-outline/10" key={order.id}>
                      <td className="px-4 py-4">
                        <div>
                          <p className="font-bold text-ink">#{order.id}</p>
                          <p className="text-xs text-muted">{order.items.length} mặt hàng</p>
                        </div>
                      </td>
                      <td className="px-4 py-4 font-semibold text-ink">
                        {formatCurrency(orderTotal(order))}
                      </td>
                      <td className="px-4 py-4">
                        <StatusBadge status={paymentStatus} />
                      </td>
                      <td className="px-4 py-4">
                        <StatusBadge status={shipmentStatus} />
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </section>
    </div>
  )
}
