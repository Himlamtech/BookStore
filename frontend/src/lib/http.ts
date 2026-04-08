type ServiceKey =
  | 'auth'
  | 'books'
  | 'ai'
  | 'customers'
  | 'carts'
  | 'orders'
  | 'payments'
  | 'shipments'
  | 'staff'
  | 'managers'
  | 'catalog'
  | 'reviews'
  | 'recommendations'

const SERVICE_PREFIXES: Record<ServiceKey, string> = {
  auth: '/api/auth',
  books: '/api/books',
  ai: '/api/ai',
  customers: '/api/customers',
  carts: '/api/carts',
  orders: '/api/orders',
  payments: '/api/payments',
  shipments: '/api/shipments',
  staff: '/api/staff',
  managers: '/api/managers',
  catalog: '/api/catalog',
  reviews: '/api/reviews',
  recommendations: '/api/recommendations',
}

export class ApiError extends Error {
  status: number
  details: unknown

  constructor(message: string, status: number, details: unknown) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.details = details
  }
}

const defaultErrorMessage = (status: number) => {
  switch (status) {
    case 400:
      return 'Yêu cầu không hợp lệ.'
    case 401:
      return 'Bạn cần đăng nhập để tiếp tục.'
    case 403:
      return 'Bạn không có quyền thực hiện thao tác này.'
    case 404:
      return 'Không tìm thấy tài nguyên yêu cầu.'
    case 502:
      return 'Dịch vụ backend hiện không khả dụng.'
    case 504:
      return 'Dịch vụ xử lý quá lâu, vui lòng thử lại.'
    default:
      return 'Yêu cầu thất bại.'
  }
}

const isHtmlDocument = (payload: string) => {
  const normalized = payload.trim().toLowerCase()
  return (
    normalized.startsWith('<!doctype html') ||
    normalized.startsWith('<html') ||
    normalized.includes('<body') ||
    normalized.includes('page not found at')
  )
}

const queryString = (params?: Record<string, string | number | undefined>) => {
  if (!params) {
    return ''
  }

  const search = new URLSearchParams()
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== '') {
      search.set(key, String(value))
    }
  })
  const encoded = search.toString()
  return encoded ? `?${encoded}` : ''
}

const normalizePath = (path: string) => {
  if (!path.startsWith('/')) {
    return `/${path}`
  }
  return path
}

const parsePayload = async (response: Response) => {
  const contentType = response.headers.get('content-type') || ''
  if (response.status === 204) {
    return null
  }
  if (contentType.includes('application/json')) {
    return response.json()
  }
  return response.text()
}

const errorMessage = (payload: unknown, fallback: string) => {
  if (!payload) {
    return fallback
  }
  if (typeof payload === 'string') {
    if (isHtmlDocument(payload)) {
      return fallback
    }
    return payload
  }
  if (typeof payload === 'object' && payload !== null && 'error' in payload) {
    const error = (payload as { error?: unknown }).error
    if (typeof error === 'string') {
      return error
    }
    if (typeof error === 'object' && error !== null && 'message' in error) {
      const message = (error as { message?: unknown }).message
      if (typeof message === 'string') {
        return message
      }
    }
  }
  return fallback
}

export async function requestJson<TResponse, TBody = unknown>({
  service,
  path,
  method = 'GET',
  token,
  body,
  params,
}: {
  service: ServiceKey
  path: string
  method?: 'GET' | 'POST' | 'PUT' | 'DELETE'
  token?: string | null
  body?: TBody
  params?: Record<string, string | number | undefined>
}): Promise<TResponse> {
  const headers = new Headers({
    Accept: 'application/json',
  })

  if (token) {
    headers.set('Authorization', `Bearer ${token}`)
  }
  if (body !== undefined) {
    headers.set('Content-Type', 'application/json')
  }

  const response = await fetch(
    `${SERVICE_PREFIXES[service]}${normalizePath(path)}${queryString(params)}`,
    {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    },
  )

  const payload = await parsePayload(response)
  const fallbackMessage = defaultErrorMessage(response.status)

  if (!response.ok) {
    throw new ApiError(
      errorMessage(payload, fallbackMessage),
      response.status,
      payload,
    )
  }

  return payload as TResponse
}
