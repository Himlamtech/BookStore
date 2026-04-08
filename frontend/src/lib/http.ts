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

  if (!response.ok) {
    throw new ApiError(
      errorMessage(payload, response.statusText || 'Yêu cầu thất bại'),
      response.status,
      payload,
    )
  }

  return payload as TResponse
}
