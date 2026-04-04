import { defineConfig, loadEnv } from 'vite'
import react from '@vitejs/plugin-react'

const proxyRule = (
  target: string,
  rewrite: (path: string) => string,
) => ({
  target,
  changeOrigin: true,
  rewrite,
})

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, '.', '')

  return {
    plugins: [react()],
    server: {
      host: '0.0.0.0',
      port: 8000,
      proxy: {
        '/api/auth': proxyRule(
          env.VITE_PROXY_AUTH_TARGET || 'http://localhost:8012',
          (path) => path.replace(/^\/api\/auth/, '/auth'),
        ),
        '/api/books': proxyRule(
          env.VITE_PROXY_BOOKS_TARGET || 'http://localhost:8002',
          (path) => path.replace(/^\/api\/books/, '/books'),
        ),
        '/api/ai': proxyRule(
          env.VITE_PROXY_AI_TARGET || 'http://localhost:8008',
          (path) => path.replace(/^\/api\/ai/, '/rag'),
        ),
        '/api/customers': proxyRule(
          env.VITE_PROXY_CUSTOMERS_TARGET || 'http://localhost:8001',
          (path) => path.replace(/^\/api\/customers/, '/customers'),
        ),
        '/api/carts': proxyRule(
          env.VITE_PROXY_CARTS_TARGET || 'http://localhost:8003',
          (path) =>
            path.startsWith('/api/carts/items')
              ? path.replace(/^\/api\/carts\/items/, '/cart-items')
              : path.replace(/^\/api\/carts/, '/carts'),
        ),
        '/api/orders': proxyRule(
          env.VITE_PROXY_ORDERS_TARGET || 'http://localhost:8004',
          (path) => path.replace(/^\/api\/orders/, '/orders'),
        ),
        '/api/payments': proxyRule(
          env.VITE_PROXY_PAYMENTS_TARGET || 'http://localhost:8005',
          (path) => path.replace(/^\/api\/payments/, '/payments'),
        ),
        '/api/shipments': proxyRule(
          env.VITE_PROXY_SHIPMENTS_TARGET || 'http://localhost:8006',
          (path) => path.replace(/^\/api\/shipments/, '/shipments'),
        ),
        '/api/staff': proxyRule(
          env.VITE_PROXY_STAFF_TARGET || 'http://localhost:8009',
          (path) => path.replace(/^\/api\/staff/, '/staff'),
        ),
        '/api/managers': proxyRule(
          env.VITE_PROXY_MANAGERS_TARGET || 'http://localhost:8010',
          (path) =>
            path.startsWith('/api/managers/reports')
              ? path.replace(/^\/api\/managers\/reports/, '/reports')
              : path.replace(/^\/api\/managers/, '/managers'),
        ),
        '/api/catalog': proxyRule(
          env.VITE_PROXY_CATALOG_TARGET || 'http://localhost:8011',
          (path) => path.replace(/^\/api\/catalog/, '/categories'),
        ),
        '/api/reviews': proxyRule(
          env.VITE_PROXY_REVIEWS_TARGET || 'http://localhost:8007',
          (path) => path.replace(/^\/api\/reviews/, '/reviews'),
        ),
        '/api/recommendations': proxyRule(
          env.VITE_PROXY_RECOMMENDATIONS_TARGET || 'http://localhost:8008',
          (path) => path.replace(/^\/api\/recommendations/, '/recommendations'),
        ),
      },
    },
  }
})
