import { expect, test, type Page } from '@playwright/test'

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

const staffAccount = {
  id: 21,
  name: 'Bob Staff',
  email: 'staff@example.com',
  actor_type: 'ADMIN',
  role: 'STAFF',
  profile_id: 4,
  permissions: [
    'manage_books',
    'manage_categories',
    'manage_orders',
    'manage_shipments',
    'view_customers',
  ],
  created_at: '2026-04-04T00:00:00Z',
}

const managerAccount = {
  id: 31,
  name: 'Mina Manager',
  email: 'manager@example.com',
  actor_type: 'ADMIN',
  role: 'MANAGER',
  profile_id: 2,
  permissions: [
    'manage_books',
    'manage_categories',
    'manage_orders',
    'manage_shipments',
    'view_customers',
    'manage_staff',
    'view_reports',
    'confirm_payments',
  ],
  created_at: '2026-04-04T00:00:00Z',
}

async function mockApi(page: Page) {
  await page.route('**/api/**', async (route) => {
    const url = new URL(route.request().url())
    const { pathname } = url
    const method = route.request().method()

    if (pathname === '/api/auth/me/') {
      await route.fulfill({
        status: 401,
        contentType: 'application/json',
        body: '{"error":"Invalid or expired token"}',
      })
      return
    }

    if (pathname === '/api/books/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          {
            id: 1,
            title: 'Clean Architecture',
            author: 'Robert C. Martin',
            price: '19.99',
            stock: 8,
            catalog_id: 1,
            created_at: '2026-04-04T00:00:00Z',
          },
          {
            id: 2,
            title: 'Domain-Driven Design',
            author: 'Eric Evans',
            price: '24.99',
            stock: 5,
            catalog_id: 1,
            created_at: '2026-04-04T00:00:00Z',
          },
          {
            id: 3,
            title: 'Building Microservices',
            author: 'Sam Newman',
            price: '21.99',
            stock: 3,
            catalog_id: 2,
            created_at: '2026-04-04T00:00:00Z',
          },
        ]),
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

    if (pathname === '/api/carts/7/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          id: 3,
          customer_id: 7,
          created_at: customerAccount.created_at,
          items: [],
        }),
      })
      return
    }

    if (pathname === '/api/orders/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([]),
      })
      return
    }

    if (pathname.startsWith('/api/recommendations/') && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          customer_id: 7,
          recommended_book_ids: [1, 2],
        }),
      })
      return
    }

    if (pathname === '/api/staff/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          {
            id: 4,
            name: 'Ops Staff',
            email: 'ops@example.com',
            role: 'EDITOR',
            created_at: '2026-04-04T00:00:00Z',
          },
        ]),
      })
      return
    }

    if (pathname === '/api/managers/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify([
          {
            id: 2,
            name: 'Mina Manager',
            email: 'manager@example.com',
            created_at: '2026-04-04T00:00:00Z',
          },
        ]),
      })
      return
    }

    if (pathname === '/api/managers/reports/overview/' && method === 'GET') {
      await route.fulfill({
        status: 200,
        contentType: 'application/json',
        body: JSON.stringify({
          total_orders: 12,
          paid_orders: 9,
          total_payments: 12,
          total_shipments: 10,
          revenue: '399.50',
          order_statuses: { PENDING: 3, CONFIRMED: 9 },
          shipment_statuses: { PENDING: 2, PROCESSING: 3, SHIPPED: 3, DELIVERED: 2 },
        }),
      })
      return
    }

    if (pathname === '/api/payments/' && method === 'GET') {
      await route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
      return
    }

    if (pathname === '/api/shipments/' && method === 'GET') {
      await route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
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
  await mockApi(page)
})

test('actor router exposes separate customer and admin entry points', async ({ page }) => {
  await page.goto('/')

  await expect(page.getByRole('heading', { name: /Chọn vài cuốn thật đáng đọc/i })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Bắt đầu mua sách' })).toBeVisible()
  await expect(page.getByRole('button', { name: 'Đăng nhập staff' })).toBeVisible()
  await expect(page.getByRole('link', { name: 'Đăng ký' })).toBeVisible()

  await page.getByRole('button', { name: 'Đăng nhập staff' }).click()
  await expect(page).toHaveURL(/\/admin\/login$/)
})

test('customer login navigates to the customer lane', async ({ page }) => {
  await page.route('**/api/customers/7/', async (route) => {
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
  })
  await page.route('**/api/carts/7/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        id: 3,
        customer_id: 7,
        created_at: customerAccount.created_at,
        items: [],
      }),
    })
  })
  await page.route('**/api/orders/', async (route) => {
    await route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
  })
  await page.route('**/api/recommendations/7/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        customer_id: 7,
        recommended_book_ids: [],
        recommendations: [],
        mode: 'personalized',
        profile_summary: 'Mock customer profile.',
      }),
    })
  })
  await page.route('**/api/books/', async (route) => {
    await route.fulfill({ status: 200, contentType: 'application/json', body: '[]' })
  })
  await page.route('**/api/auth/login/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        token: 'customer-token',
        account: customerAccount,
      }),
    })
  })
  await page.route('**/api/auth/me/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(customerAccount),
    })
  })

  await page.goto('/customer/login')
  await page.getByLabel('Email').fill(customerAccount.email)
  await page.getByLabel('Mật khẩu').fill('secret123')
  await page.getByRole('button', { name: 'Đăng nhập khách hàng' }).click()

  await expect(page).toHaveURL(/\/customer$/)
  await expect(page.getByRole('heading', { level: 1 })).toContainText('Xin chào')
  await expect(page.getByRole('heading', { level: 1 })).toContainText(
    'Bộ sưu tập tiếp theo đang chờ bạn.',
  )
})

test('admin login navigates staff accounts into the admin lane', async ({ page }) => {
  await page.route('**/api/auth/login/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        token: 'staff-token',
        account: staffAccount,
      }),
    })
  })
  await page.route('**/api/auth/me/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(staffAccount),
    })
  })

  await page.goto('/admin/login')
  await page.getByLabel('Email').fill(staffAccount.email)
  await page.getByLabel('Mật khẩu').fill('secret123')
  await page.getByRole('button', { name: 'Đăng nhập admin' }).click()

  await expect(page).toHaveURL(/\/admin\/staff$/)
  await expect(page.getByRole('heading', { name: /Cockpit vận hành/i })).toBeVisible()
})

test('admin login rejects a customer account with a lane mismatch message', async ({ page }) => {
  await page.route('**/api/auth/login/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        token: 'customer-token',
        account: customerAccount,
      }),
    })
  })

  await page.goto('/admin/login')
  await page.getByLabel('Email').fill(customerAccount.email)
  await page.getByLabel('Mật khẩu').fill('secret123')
  await page.getByRole('button', { name: 'Đăng nhập admin' }).click()

  await expect(page).toHaveURL(/\/admin\/login$/)
  await expect(page.getByText('Tài khoản này thuộc storefront khách hàng. Hãy dùng cổng khách hàng.')).toBeVisible()
})

test('admin login navigates manager accounts into the manager workspace', async ({ page }) => {
  await page.route('**/api/auth/login/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify({
        token: 'manager-token',
        account: managerAccount,
      }),
    })
  })
  await page.route('**/api/auth/me/', async (route) => {
    await route.fulfill({
      status: 200,
      contentType: 'application/json',
      body: JSON.stringify(managerAccount),
    })
  })

  await page.goto('/admin/login')
  await page.getByLabel('Email').fill(managerAccount.email)
  await page.getByLabel('Mật khẩu').fill('secret123')
  await page.getByRole('button', { name: 'Đăng nhập admin' }).click()

  await expect(page).toHaveURL(/\/admin\/manager$/)
  await expect(page.getByRole('heading', { name: /Bảng điều hành chiến lược/i })).toBeVisible()
})
