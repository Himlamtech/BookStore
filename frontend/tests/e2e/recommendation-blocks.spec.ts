import { expect, test, type Page } from '@playwright/test'

const authStorageKey = 'modern-curator-auth-token'

const customerAccount = {
  id: 11,
  name: 'Alice Reader',
  email: 'alice@example.com',
  actor_type: 'USER',
  role: 'CUSTOMER',
  profile_id: 7,
  permissions: ['browse_books', 'manage_cart', 'checkout', 'view_orders', 'review_books'],
  created_at: '2026-04-04T00:00:00Z',
}

const books = [
  {
    id: 1,
    title: 'Clean Architecture',
    author: 'Robert C. Martin',
    summary: 'A guide to practical software structure.',
    price: '19.99',
    stock: 8,
    catalog_id: 1,
    created_at: '2026-04-04T00:00:00Z',
  },
  {
    id: 2,
    title: 'Domain-Driven Design',
    author: 'Eric Evans',
    summary: 'Strategic and tactical DDD patterns.',
    price: '24.99',
    stock: 5,
    catalog_id: 1,
    created_at: '2026-04-04T00:00:00Z',
  },
  {
    id: 3,
    title: 'Building Microservices',
    author: 'Sam Newman',
    summary: 'Operational patterns for distributed systems.',
    price: '21.99',
    stock: 3,
    catalog_id: 2,
    created_at: '2026-04-04T00:00:00Z',
  },
  {
    id: 4,
    title: 'The Pragmatic Programmer',
    author: 'Andrew Hunt',
    summary: 'Habits and heuristics for software teams.',
    price: '18.50',
    stock: 7,
    catalog_id: 1,
    created_at: '2026-04-04T00:00:00Z',
  },
]

async function mockRecommendationApi(page: Page) {
  await page.route('**/api/**', async (route) => {
    const url = new URL(route.request().url())
    const { pathname } = url
    const method = route.request().method()

    if (pathname === '/api/auth/me/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(customerAccount),
      })
      return
    }

    if (pathname === '/api/customers/7/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: 7,
          name: customerAccount.name,
          email: customerAccount.email,
          created_at: customerAccount.created_at,
        }),
      })
      return
    }

    if (pathname === '/api/books/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(books),
      })
      return
    }

    if (pathname === '/api/books/1/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(books[0]),
      })
      return
    }

    if (pathname === '/api/catalog/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          { id: 1, name: 'Architecture', description: 'Software architecture titles' },
          { id: 2, name: 'Microservices', description: 'Distributed systems titles' },
        ]),
      })
      return
    }

    if (pathname === '/api/reviews/book/1/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([]),
      })
      return
    }

    if (pathname === '/api/carts/7/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: 3,
          customer_id: 7,
          created_at: customerAccount.created_at,
          items: [{ id: 91, cart: 3, book_id: 1, quantity: 1 }],
        }),
      })
      return
    }

    if (pathname === '/api/orders/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          {
            id: 51,
            customer_id: 7,
            status: 'CONFIRMED',
            created_at: '2026-04-04T00:00:00Z',
            items: [{ id: 501, order: 51, book_id: 2, quantity: 1, unit_price: '24.99' }],
          },
        ]),
      })
      return
    }

    if (pathname === '/api/payments/51/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([]),
      })
      return
    }

    if (pathname === '/api/shipments/51/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([]),
      })
      return
    }

    if (pathname === '/api/recommendations/7/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          customer_id: 7,
          recommended_book_ids: [1, 2, 3, 4],
          recommendations: [
            { book_id: 1, score: 0.95, reason: 'Trung khớp sở thích ở nhóm Architecture.' },
            { book_id: 2, score: 0.93, reason: 'Được độc giả đánh giá tốt (4.8/5).' },
            { book_id: 3, score: 0.9, reason: 'Nội dung gần với hồ sơ đọc hiện tại.' },
            { book_id: 4, score: 0.88, reason: 'Phù hợp với tín hiệu mua hàng gần đây.' },
          ],
          mode: 'personalized',
          profile_summary:
            'Customer tends to browse architecture and distributed systems books.',
        }),
      })
      return
    }

    await route.fulfill({
      status: 404,
      contentType: 'application/json',
      body: JSON.stringify({ error: `Unhandled mock for ${method} ${pathname}` }),
    })
  })
}

test.beforeEach(async ({ page }) => {
  await page.addInitScript(([key]) => {
    window.localStorage.setItem(key, 'customer-token')
  }, [authStorageKey])
  await mockRecommendationApi(page)
})

test('required customer surfaces expose smart recommendation blocks', async ({ page }) => {
  await page.goto('/customer')
  await page.waitForLoadState('networkidle')
  await expect(
    page.getByRole('heading', { name: 'Gợi ý dành riêng cho bạn' }),
  ).toBeVisible({ timeout: 15_000 })
  await expect(page.getByText('Domain-Driven Design')).toBeVisible({ timeout: 15_000 })

  await page.goto('/books/1')
  await page.waitForLoadState('networkidle')
  await expect(page.getByRole('heading', { name: 'Có thể bạn sẽ thích' })).toBeVisible({
    timeout: 15_000,
  })
  await expect(page.getByText('Building Microservices').first()).toBeVisible({
    timeout: 15_000,
  })

  await page.goto('/cart')
  await page.waitForLoadState('networkidle')
  await expect(
    page.getByRole('heading', { name: 'Gợi ý mua kèm trước khi checkout' }),
  ).toBeVisible({ timeout: 15_000 })
  await expect(page.getByText('The Pragmatic Programmer')).toBeVisible({ timeout: 15_000 })

  await page.goto('/orders')
  await page.waitForLoadState('networkidle')
  await expect(page.getByRole('heading', { name: 'Tiếp tục bộ sưu tập của bạn' })).toBeVisible({
    timeout: 15_000,
  })
  await expect(page.getByText('Building Microservices').first()).toBeVisible({
    timeout: 15_000,
  })
})

test('book detail prompts guests to log in for personalized recommendations', async ({ page }) => {
  await page.addInitScript(([key]) => {
    window.localStorage.removeItem(key)
  }, [authStorageKey])
  await page.unroute('**/api/**')
  await page.route('**/api/**', async (route) => {
    const url = new URL(route.request().url())
    const { pathname } = url
    const method = route.request().method()

    if (pathname === '/api/books/1/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(books[0]),
      })
      return
    }

    if (pathname === '/api/catalog/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          { id: 1, name: 'Architecture', description: 'Software architecture titles' },
        ]),
      })
      return
    }

    if (pathname === '/api/reviews/book/1/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([]),
      })
      return
    }

    if (pathname === '/api/books/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify(books),
      })
      return
    }

    await route.fulfill({
      status: 404,
      contentType: 'application/json',
      body: JSON.stringify({ error: `Unhandled mock for ${method} ${pathname}` }),
    })
  })

  await page.goto('/books/1')
  await page.waitForLoadState('networkidle')

  await expect(
    page.getByRole('heading', { name: 'Đăng nhập để xem gợi ý cá nhân hóa' }),
  ).toBeVisible({ timeout: 15_000 })
})
