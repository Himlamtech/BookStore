import { ApiError, requestJson } from './http'
import type {
  Account,
  AuthResponse,
  Book,
  Cart,
  Category,
  Customer,
  Manager,
  Order,
  Payment,
  RagQueryPayload,
  RecommendationExplainPayload,
  RecommendationPayload,
  ReportOverview,
  Review,
  Shipment,
  StaffMember,
} from './types'

export const authApi = {
  login: (payload: { email: string; password: string }) =>
    requestJson<AuthResponse, typeof payload>({
      service: 'auth',
      path: '/login/',
      method: 'POST',
      body: payload,
    }),
  registerCustomer: (payload: {
    name: string
    email: string
    password: string
  }) =>
    requestJson<AuthResponse, typeof payload & { role: string }>({
      service: 'auth',
      path: '/register/',
      method: 'POST',
      body: {
        ...payload,
        role: 'CUSTOMER',
      },
    }),
  me: (token: string) =>
    requestJson<Account>({
      service: 'auth',
      path: '/me/',
      token,
    }),
}

export const booksApi = {
  list: (filters?: {
    q?: string
    category_id?: string
    stock?: string
    sort?: string
  }) =>
    requestJson<Book[]>({
      service: 'books',
      path: '/',
      params: filters,
    }),
  get: (bookId: number) =>
    requestJson<Book>({
      service: 'books',
      path: `/${bookId}/`,
    }),
}

export const catalogApi = {
  list: () =>
    requestJson<Category[]>({
      service: 'catalog',
      path: '/',
    }),
}

export const customersApi = {
  get: (customerId: number, token: string) =>
    requestJson<Customer>({
      service: 'customers',
      path: `/${customerId}/`,
      token,
    }),
  list: (token: string) =>
    requestJson<Customer[]>({
      service: 'customers',
      path: '/',
      token,
    }),
}

export const cartsApi = {
  get: (customerId: number, token: string) =>
    requestJson<Cart>({
      service: 'carts',
      path: `/${customerId}/`,
      token,
    }),
  itemCount: async (customerId: number, token: string) => {
    try {
      const cart = await cartsApi.get(customerId, token)
      return cart.items.length
    } catch (error) {
      if (
        error instanceof ApiError &&
        [401, 404, 502, 504].includes(error.status)
      ) {
        return 0
      }
      throw error
    }
  },
  addItem: (
    token: string,
    payload: {
      cart: number
      book_id: number
      quantity: number
    },
  ) =>
    requestJson({
      service: 'carts',
      path: '/items/',
      method: 'POST',
      token,
      body: payload,
    }),
  updateItem: (
    token: string,
    itemId: number,
    payload: {
      quantity: number
    },
  ) =>
    requestJson({
      service: 'carts',
      path: `/items/${itemId}/`,
      method: 'PUT',
      token,
      body: payload,
    }),
  deleteItem: (token: string, itemId: number) =>
    requestJson<null>({
      service: 'carts',
      path: `/items/${itemId}/`,
      method: 'DELETE',
      token,
    }),
}

export const ordersApi = {
  list: (token: string) =>
    requestJson<Order[]>({
      service: 'orders',
      path: '/',
      token,
    }),
  get: (orderId: number, token: string) =>
    requestJson<Order>({
      service: 'orders',
      path: `/${orderId}/`,
      token,
    }),
  create: (
    token: string,
    payload: {
      customer_id: number
      items: Array<{
        book_id: number
        quantity: number
        unit_price: string
      }>
      payment_method: string
      shipping_address: string
    },
  ) =>
    requestJson<Order, typeof payload>({
      service: 'orders',
      path: '/',
      method: 'POST',
      token,
      body: payload,
    }),
  updateStatus: (
    token: string,
    orderId: number,
    payload: { status: string },
  ) =>
    requestJson<Order, typeof payload>({
      service: 'orders',
      path: `/${orderId}/status/`,
      method: 'PUT',
      token,
      body: payload,
    }),
}

export const paymentsApi = {
  list: (token: string, filters?: { status?: string }) =>
    requestJson<Payment[]>({
      service: 'payments',
      path: '/',
      token,
      params: filters,
    }),
  byOrder: (token: string, orderId: number) =>
    requestJson<Payment[]>({
      service: 'payments',
      path: `/${orderId}/`,
      token,
    }),
  confirm: (token: string, paymentId: number) =>
    requestJson<Payment>({
      service: 'payments',
      path: `/${paymentId}/confirm/`,
      method: 'POST',
      token,
    }),
  complete: (token: string, paymentId: number) =>
    requestJson<Payment>({
      service: 'payments',
      path: `/${paymentId}/complete/`,
      method: 'POST',
      token,
    }),
  cancel: (token: string, paymentId: number) =>
    requestJson<Payment>({
      service: 'payments',
      path: `/${paymentId}/cancel/`,
      method: 'POST',
      token,
    }),
}

export const shipmentsApi = {
  list: (token: string, filters?: { status?: string }) =>
    requestJson<Shipment[]>({
      service: 'shipments',
      path: '/',
      token,
      params: filters,
    }),
  byOrder: (token: string, orderId: number) =>
    requestJson<Shipment[]>({
      service: 'shipments',
      path: `/${orderId}/`,
      token,
    }),
  updateStatus: (
    token: string,
    shipmentId: number,
    payload: { status: string },
  ) =>
    requestJson<Shipment, typeof payload>({
      service: 'shipments',
      path: `/${shipmentId}/status/`,
      method: 'PUT',
      token,
      body: payload,
    }),
  cancel: (token: string, shipmentId: number) =>
    requestJson<Shipment>({
      service: 'shipments',
      path: `/${shipmentId}/cancel/`,
      method: 'POST',
      token,
    }),
}

export const reviewsApi = {
  list: (filters?: { customer_id?: number | string; book_id?: number | string }) =>
    requestJson<Review[]>({
      service: 'reviews',
      path: '/',
      params: filters,
    }),
  byCustomer: (customerId: number, token: string) =>
    requestJson<Review[]>({
      service: 'reviews',
      path: `/customer/${customerId}/`,
      token,
    }),
  byBook: (bookId: number) =>
    requestJson<Review[]>({
      service: 'reviews',
      path: `/book/${bookId}/`,
    }),
  create: (
    token: string,
    payload: {
      customer_id?: number
      book_id: number
      rating: number
      comment: string
    },
  ) =>
    requestJson<Review, typeof payload>({
      service: 'reviews',
      path: '/create/',
      method: 'POST',
      token,
      body: payload,
    }),
  delete: (token: string, reviewId: number) =>
    requestJson<null>({
      service: 'reviews',
      path: `/${reviewId}/`,
      method: 'DELETE',
      token,
    }),
}

export const recommendationsApi = {
  get: (customerId: number, token: string) =>
    requestJson<RecommendationPayload>({
      service: 'recommendations',
      path: `/${customerId}/`,
      token,
    }),
  explain: (
    token: string,
    payload: {
      customer_id: number
      book_id: number
    },
  ) =>
    requestJson<RecommendationExplainPayload, typeof payload>({
      service: 'recommendations',
      path: '/explain/',
      method: 'POST',
      token,
      body: payload,
    }),
}

export const aiApi = {
  ask: (
    payload: {
      question: string
      customer_id?: number
      book_id?: number
    },
    token?: string | null,
  ) =>
    requestJson<RagQueryPayload, typeof payload>({
      service: 'ai',
      path: '/query/',
      method: 'POST',
      token,
      body: payload,
    }),
  status: () =>
    requestJson<{
      ok: boolean
      vector_index_ready: boolean
      recommendation_cache_count: number
    }>({
      service: 'ai',
      path: '/status/',
    }),
}

export const staffApi = {
  list: (token: string) =>
    requestJson<StaffMember[]>({
      service: 'staff',
      path: '/',
      token,
    }),
}

export const managersApi = {
  list: (token: string) =>
    requestJson<Manager[]>({
      service: 'managers',
      path: '/',
      token,
    }),
  reportOverview: (token: string) =>
    requestJson<ReportOverview>({
      service: 'managers',
      path: '/reports/overview/',
      token,
    }),
}
