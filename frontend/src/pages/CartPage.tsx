import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { type FormEvent, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { booksApi, cartsApi, ordersApi } from '../lib/api'
import { useAuth } from '../lib/auth'
import { ApiError } from '../lib/http'
import { formatCurrency } from '../lib/utils'
import { Button } from '../components/ui/Button'
import { EmptyState } from '../components/ui/EmptyState'
import { Notice } from '../components/ui/Notice'
import { Panel } from '../components/ui/Panel'
import { RecommendationShelf } from '../components/ui/RecommendationShelf'

export function CartPage() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const { account, token } = useAuth()
  const customerId = account?.profile_id ?? 0

  const [shippingAddress, setShippingAddress] = useState('')
  const [paymentMethod, setPaymentMethod] = useState<'CARD' | 'COD' | 'BANKING'>('CARD')
  const [error, setError] = useState<string | null>(null)

  const cartQuery = useQuery({
    queryKey: ['customer-cart', customerId],
    queryFn: () => cartsApi.get(customerId, token!),
    enabled: !!token && !!customerId,
  })
  const booksQuery = useQuery({
    queryKey: ['cart-books'],
    queryFn: () => booksApi.list(),
  })

  const booksById = Object.fromEntries((booksQuery.data ?? []).map((book) => [book.id, book]))
  const cart = cartQuery.data
  const cartBookIds = cart?.items.map((item) => item.book_id) ?? []

  const updateItemMutation = useMutation({
    mutationFn: ({
      itemId,
      quantity,
    }: {
      itemId: number
      quantity: number
    }) => cartsApi.updateItem(token!, itemId, { quantity }),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['customer-cart', customerId] })
      await queryClient.invalidateQueries({ queryKey: ['nav-cart', customerId] })
    },
  })

  const deleteItemMutation = useMutation({
    mutationFn: (itemId: number) => cartsApi.deleteItem(token!, itemId),
    onSuccess: async () => {
      await queryClient.invalidateQueries({ queryKey: ['customer-cart', customerId] })
      await queryClient.invalidateQueries({ queryKey: ['nav-cart', customerId] })
    },
  })

  const checkoutMutation = useMutation({
    mutationFn: async () => {
      if (!cart || !account?.profile_id) {
        throw new ApiError('Giỏ hàng chưa sẵn sàng để checkout.', 400, null)
      }
      const payload = {
        customer_id: account.profile_id,
        items: cart.items.map((item) => {
          const book = booksById[item.book_id]
          return {
            book_id: item.book_id,
            quantity: item.quantity,
            unit_price: book?.price || '0',
          }
        }),
        payment_method: paymentMethod,
        shipping_address: shippingAddress,
      }

      const order = await ordersApi.create(token!, payload)
      await Promise.allSettled(
        cart.items.map((item) => cartsApi.deleteItem(token!, item.id)),
      )
      return order
    },
    onSuccess: async (order) => {
      setError(null)
      await queryClient.invalidateQueries({ queryKey: ['customer-cart', customerId] })
      await queryClient.invalidateQueries({ queryKey: ['nav-cart', customerId] })
      await queryClient.invalidateQueries({ queryKey: ['customer-orders'] })
      navigate(`/orders/${order.id}`)
    },
    onError: (mutationError) => {
      setError(
        mutationError instanceof ApiError
          ? mutationError.message
          : 'Không thể hoàn tất checkout.',
      )
    },
  })

  const total =
    cart?.items.reduce((sum, item) => {
      const book = booksById[item.book_id]
      return sum + Number(book?.price || 0) * item.quantity
    }, 0) ?? 0

  const handleCheckout = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    try {
      await checkoutMutation.mutateAsync()
    } catch {
      // Error state is handled by onError to keep the UI consistent.
    }
  }

  return (
    <div className="page-frame pb-20 pt-10">
      <section className="rounded-pane bg-surface-low p-8 shadow-panel md:p-10">
        <p className="font-mono text-xs font-bold uppercase tracking-[0.32em] text-walnut">
          Cart
        </p>
        <h1 className="mt-4 font-headline text-5xl font-bold text-ink">Giỏ hàng biên tập</h1>
      </section>

      <section className="mt-12 grid gap-8 lg:grid-cols-[1.15fr_0.85fr]">
        <Panel>
          <div className="flex items-center justify-between">
            <h2 className="font-headline text-3xl font-bold text-ink">Mặt hàng hiện tại</h2>
            <span className="text-sm font-semibold text-muted">
              {cart?.items.length ?? 0} mục
            </span>
          </div>

          <div className="mt-8 space-y-4">
            {cart?.items.length ? (
              cart.items.map((item) => {
                const book = booksById[item.book_id]
                return (
                  <article className="rounded-pane bg-surface-low p-5" key={item.id}>
                    <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
                      <div>
                        <p className="font-headline text-2xl font-bold text-ink">
                          {book?.title || `Sách #${item.book_id}`}
                        </p>
                        <p className="mt-1 text-sm text-muted">{book?.author || 'Tác giả chưa rõ'}</p>
                        <p className="mt-2 text-sm font-bold text-walnut">
                          {formatCurrency(book?.price || 0)}
                        </p>
                      </div>
                      <div className="flex flex-wrap items-center gap-3">
                        <Button
                          disabled={item.quantity <= 1 || updateItemMutation.isPending}
                          onClick={() =>
                            updateItemMutation.mutate({
                              itemId: item.id,
                              quantity: item.quantity - 1,
                            })
                          }
                          variant="ghost"
                        >
                          -
                        </Button>
                        <span className="min-w-10 text-center font-bold text-ink">
                          {item.quantity}
                        </span>
                        <Button
                          disabled={updateItemMutation.isPending}
                          onClick={() =>
                            updateItemMutation.mutate({
                              itemId: item.id,
                              quantity: item.quantity + 1,
                            })
                          }
                          variant="ghost"
                        >
                          +
                        </Button>
                        <Button
                          disabled={deleteItemMutation.isPending}
                          onClick={() => deleteItemMutation.mutate(item.id)}
                          variant="danger"
                        >
                          Xóa
                        </Button>
                      </div>
                    </div>
                  </article>
                )
              })
            ) : (
              <EmptyState
                description="Hãy thêm sách trước khi checkout."
                title="Giỏ hàng đang trống"
              />
            )}
          </div>
        </Panel>

        <Panel>
          <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
            Checkout
          </p>
          <h2 className="mt-2 font-headline text-3xl font-bold text-ink">Hoàn tất đơn hàng</h2>
          <form className="mt-6 space-y-4" onSubmit={handleCheckout}>
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-ink">Địa chỉ nhận hàng</span>
              <textarea
                className="min-h-28 w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) => setShippingAddress(event.target.value)}
                required
                value={shippingAddress}
              />
            </label>
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-ink">Phương thức thanh toán</span>
              <select
                className="w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) =>
                  setPaymentMethod(event.target.value as 'CARD' | 'COD' | 'BANKING')
                }
                value={paymentMethod}
              >
                <option value="CARD">Thẻ</option>
                <option value="COD">Thanh toán khi nhận hàng</option>
                <option value="BANKING">Chuyển khoản</option>
              </select>
            </label>

            <div className="rounded-pane bg-surface-low px-5 py-4">
              <div className="flex items-center justify-between text-sm text-muted">
                <span>Tạm tính</span>
                <span>{formatCurrency(total)}</span>
              </div>
              <div className="mt-3 flex items-center justify-between font-headline text-2xl font-bold text-ink">
                <span>Tổng thanh toán</span>
                <span>{formatCurrency(total)}</span>
              </div>
            </div>

            {error && (
              <Notice description={error} title="Checkout thất bại" tone="danger" />
            )}

            <Button
              className="w-full"
              disabled={!cart?.items.length || checkoutMutation.isPending}
              type="submit"
            >
              {checkoutMutation.isPending ? 'Đang tạo đơn...' : 'Xác nhận checkout'}
            </Button>
          </form>
        </Panel>
      </section>

      <section className="mt-10">
        <RecommendationShelf
          customerId={customerId}
          excludeBookIds={cartBookIds}
          placement="cart"
          token={token}
        />
      </section>
    </div>
  )
}
