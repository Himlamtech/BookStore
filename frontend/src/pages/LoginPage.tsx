import { type FormEvent, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { Button } from '../components/ui/Button'
import { Notice } from '../components/ui/Notice'
import { ApiError } from '../lib/http'
import {
  isRoleAllowedInLane,
  type AuthLane,
  roleHome,
  useAuth,
} from '../lib/auth'

const copyByLane: Record<
  AuthLane,
  {
    eyebrow: string
    title: string
    description: string
    sessionEyebrow: string
    sessionTitle: string
    submit: string
    pending: string
    mismatch: string
    helper: string
    helperTo: string
    helperLabel: string
    accentClass: string
  }
> = {
  customer: {
    eyebrow: 'Customer Access',
    title: 'Đăng nhập khách hàng.',
    description: '',
    sessionEyebrow: 'Phiên khách hàng',
    sessionTitle: 'Chào mừng trở lại',
    submit: 'Đăng nhập khách hàng',
    pending: 'Đang xác thực...',
    mismatch: 'Tài khoản này thuộc khu vực quản trị. Hãy dùng cổng admin.',
    helper: 'Chưa có tài khoản khách hàng?',
    helperTo: '/customer/register',
    helperLabel: 'Tạo tài khoản mới',
    accentClass: 'bg-surface-low',
  },
  admin: {
    eyebrow: 'Admin Access',
    title: 'Đăng nhập quản trị.',
    description: '',
    sessionEyebrow: 'Admin',
    sessionTitle: 'Admin Login',
    submit: 'Đăng nhập Admin',
    pending: 'Đang xác thực...',
    mismatch: 'Tài khoản này thuộc storefront khách hàng. Hãy dùng cổng khách hàng.',
    helper: 'Bạn cần tài khoản khách hàng?',
    helperTo: '/customer/login',
    helperLabel: 'Đổi sang Customer',
    accentClass: 'bg-forest text-white',
  },
}

export function LoginPage({ lane = 'customer' }: { lane?: AuthLane }) {
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()
  const { login, logout } = useAuth()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)
  const copy = copyByLane[lane]

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    setIsSubmitting(true)

    try {
      const response = await login({ email, password })
      if (!isRoleAllowedInLane(response.account.role, lane)) {
        logout()
        setError(copy.mismatch)
        return
      }
      navigate(searchParams.get('next') || roleHome(response.account.role), {
        replace: true,
      })
    } catch (requestError) {
      setError(
        requestError instanceof ApiError
          ? requestError.message
          : 'Không thể đăng nhập lúc này.',
      )
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="page-frame flex min-h-[calc(100vh-5rem)] items-center py-12">
      <div className="grid w-full gap-8 lg:grid-cols-[1.1fr_0.9fr]">
        <section className={`rounded-pane p-10 shadow-panel ${copy.accentClass}`}>
          <p
            className={`font-mono text-xs font-bold uppercase tracking-[0.32em] ${
              lane === 'admin' ? 'text-amber/75' : 'text-walnut'
            }`}
          >
            {copy.eyebrow}
          </p>
          <h1
            className={`mt-4 font-headline text-5xl font-bold leading-tight ${
              lane === 'admin' ? 'text-white' : 'text-ink'
            }`}
          >
            {copy.title}
          </h1>
          <div className="mt-10 grid gap-4 md:grid-cols-3">
            <div className="rounded-pane bg-surface-lowest p-5">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Customer
              </p>
              <p className="mt-3 font-headline text-2xl font-bold">Reader</p>
            </div>
            <div className="rounded-pane bg-surface-lowest p-5">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-muted">
                Staff
              </p>
              <p className="mt-3 font-headline text-2xl font-bold">Ops</p>
            </div>
            <div className="rounded-pane bg-forest p-5 text-white">
              <p className="text-[10px] font-bold uppercase tracking-[0.22em] text-amber/75">
                Manager
              </p>
              <p className="mt-3 font-headline text-2xl font-bold">Dashboard</p>
            </div>
          </div>
        </section>

        <section className="rounded-pane bg-surface-lowest p-8 shadow-panel md:p-10">
          <p className="text-[10px] font-bold uppercase tracking-[0.26em] text-muted">
            {copy.sessionEyebrow}
          </p>
          <h2 className="mt-3 font-headline text-4xl font-bold text-ink">{copy.sessionTitle}</h2>
          <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-ink">Email</span>
              <input
                autoComplete="email"
                className="w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) => setEmail(event.target.value)}
                required
                type="email"
                value={email}
              />
            </label>
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-ink">Mật khẩu</span>
              <input
                autoComplete="current-password"
                className="w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) => setPassword(event.target.value)}
                required
                type="password"
                value={password}
              />
            </label>
            {error && (
              <Notice
                description={error}
                title="Đăng nhập không thành công"
                tone="danger"
              />
            )}
            <Button className="w-full" disabled={isSubmitting} type="submit">
              {isSubmitting ? copy.pending : copy.submit}
            </Button>
          </form>
          <p className="mt-6 text-sm text-muted">
            {copy.helper}{' '}
            <Link className="font-bold text-walnut" to={copy.helperTo}>
              {copy.helperLabel}
            </Link>
          </p>
        </section>
      </div>
    </div>
  )
}
