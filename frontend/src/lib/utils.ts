import type { Order, Payment, Shipment } from './types'

export const classNames = (...values: Array<string | false | null | undefined>) =>
  values.filter(Boolean).join(' ')

export const formatCurrency = (value: number | string) =>
  new Intl.NumberFormat('vi-VN', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(Number(value || 0))

export const formatDateTime = (value: string) =>
  new Intl.DateTimeFormat('vi-VN', {
    dateStyle: 'medium',
    timeStyle: 'short',
  }).format(new Date(value))

export const formatDate = (value: string) =>
  new Intl.DateTimeFormat('vi-VN', {
    dateStyle: 'medium',
  }).format(new Date(value))

export const orderTotal = (order: Order) =>
  order.items.reduce(
    (total, item) => total + Number(item.unit_price) * item.quantity,
    0,
  )

export const paymentForOrder = (payments: Payment[], orderId: number) =>
  payments.filter((payment) => payment.order_id === orderId)

export const shipmentForOrder = (shipments: Shipment[], orderId: number) =>
  shipments.filter((shipment) => shipment.order_id === orderId)

export const latestPaymentStatus = (payments: Payment[]) =>
  payments[0]?.status ?? 'PENDING'

export const latestShipmentStatus = (shipments: Shipment[]) =>
  shipments[0]?.status ?? 'PENDING'

export const ratingAverage = (ratings: number[]) =>
  ratings.length
    ? (ratings.reduce((sum, rating) => sum + rating, 0) / ratings.length).toFixed(1)
    : 'N/A'

export const sortByNewest = <T extends { created_at: string }>(items: T[]) =>
  [...items].sort(
    (left, right) =>
      new Date(right.created_at).getTime() - new Date(left.created_at).getTime(),
  )
