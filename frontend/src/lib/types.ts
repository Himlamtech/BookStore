export type Role = 'CUSTOMER' | 'STAFF' | 'MANAGER' | 'SYSTEM'

export interface Account {
  id: number
  name: string
  email: string
  actor_type: string
  role: Role
  profile_id: number | null
  permissions: string[]
  created_at: string
}

export interface AuthResponse {
  token: string
  account: Account
}

export interface Book {
  id: number
  title: string
  author: string
  summary: string
  price: string
  stock: number
  catalog_id: number | null
  created_at: string
}

export interface Category {
  id: number
  name: string
  description: string
}

export interface Customer {
  id: number
  name: string
  email: string
  created_at: string
}

export interface CartItem {
  id: number
  cart: number
  book_id: number
  quantity: number
}

export interface Cart {
  id: number
  customer_id: number
  created_at: string
  items: CartItem[]
}

export interface OrderItem {
  id: number
  order: number
  book_id: number
  quantity: number
  unit_price: string
}

export interface Order {
  id: number
  customer_id: number
  status: 'PENDING' | 'CONFIRMED' | 'CANCELLED'
  created_at: string
  items: OrderItem[]
}

export interface Payment {
  id: number
  order_id: number
  amount: string
  method: 'CARD' | 'COD' | 'BANKING'
  status:
    | 'PENDING'
    | 'RESERVED'
    | 'CONFIRMED'
    | 'COMPLETED'
    | 'FAILED'
    | 'CANCELLED'
  invoice_number: string
  invoice_status: string
  invoice_issued_at: string
  created_at: string
}

export interface Shipment {
  id: number
  order_id: number
  address: string
  status:
    | 'PENDING'
    | 'PROCESSING'
    | 'SHIPPED'
    | 'DELIVERED'
    | 'FAILED'
    | 'CANCELLED'
  created_at: string
}

export interface Review {
  id: number
  customer_id: number
  book_id: number
  rating: number
  comment: string
  created_at: string
}

export interface StaffMember {
  id: number
  name: string
  email: string
  role: string
  created_at: string
}

export interface Manager {
  id: number
  name: string
  email: string
  created_at: string
}

export interface ReportOverview {
  total_orders: number
  paid_orders: number
  total_payments: number
  total_shipments: number
  revenue: string
  order_statuses: Record<string, number>
  shipment_statuses: Record<string, number>
}

export interface RecommendationEntry {
  book_id: number
  score: number
  reason: string
}

export interface RecommendationPayload {
  customer_id: number
  recommended_book_ids: number[]
  recommendations: RecommendationEntry[]
  mode: string
  profile_summary: string
}

export interface RecommendationExplainPayload {
  customer_id: number
  book_id: number
  profile_summary: string
  explanation: string
  mode: string
}

export interface RagSource {
  book_id: number
  title: string
  author: string
  category_name: string
  summary: string
  average_rating: number
  review_count: number
  score: number
}

export interface RagQueryPayload {
  answer: string
  sources: RagSource[]
  matched_books: number[]
  citations: Array<{
    book_id: number
    title: string
  }>
  model_used: string
  fallback_used: boolean
  grounded: boolean
}
