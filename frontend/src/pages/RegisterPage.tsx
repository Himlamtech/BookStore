import { type FormEvent, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Button } from '../components/ui/Button'
import { Notice } from '../components/ui/Notice'
import { ApiError } from '../lib/http'
import { useAuth } from '../lib/auth'

export function RegisterPage() {
  const navigate = useNavigate()
  const { registerCustomer } = useAuth()
  const [form, setForm] = useState({
    name: '',
    email: '',
    password: '',
  })
  const [error, setError] = useState<string | null>(null)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    setError(null)
    setIsSubmitting(true)

    try {
      await registerCustomer(form)
      navigate('/customer', { replace: true })
    } catch (requestError) {
      setError(
        requestError instanceof ApiError
          ? requestError.message
          : 'Không thể tạo tài khoản lúc này.',
      )
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div className="page-frame flex min-h-[calc(100vh-5rem)] items-center py-12">
      <div className="grid w-full gap-8 lg:grid-cols-[0.95fr_1.05fr]">
        <section className="rounded-pane bg-forest p-10 text-white shadow-panel">
          <p className="text-[10px] font-bold uppercase tracking-[0.32em] text-amber/75">
            Sign Up
          </p>
          <h1 className="mt-4 font-headline text-5xl font-bold leading-tight">
            Tạo tài khoản khách hàng.
          </h1>
        </section>

        <section className="rounded-pane bg-surface-lowest p-8 shadow-panel md:p-10">
          <p className="text-[10px] font-bold uppercase tracking-[0.26em] text-muted">
            Customer
          </p>
          <h2 className="mt-3 font-headline text-4xl font-bold text-ink">
            Hồ sơ mới
          </h2>
          <form className="mt-8 space-y-5" onSubmit={handleSubmit}>
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-ink">Họ và tên</span>
              <input
                className="w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) =>
                  setForm((current) => ({ ...current, name: event.target.value }))
                }
                required
                type="text"
                value={form.name}
              />
            </label>
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-ink">Email</span>
              <input
                autoComplete="email"
                className="w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                onChange={(event) =>
                  setForm((current) => ({ ...current, email: event.target.value }))
                }
                required
                type="email"
                value={form.email}
              />
            </label>
            <label className="block">
              <span className="mb-2 block text-sm font-semibold text-ink">Mật khẩu</span>
              <input
                autoComplete="new-password"
                className="w-full rounded-pane border border-outline/20 bg-background px-4 py-3 outline-none transition focus:border-walnut"
                minLength={6}
                onChange={(event) =>
                  setForm((current) => ({ ...current, password: event.target.value }))
                }
                required
                type="password"
                value={form.password}
              />
            </label>
            {error && (
              <Notice
                description={error}
                title="Tạo tài khoản không thành công"
                tone="danger"
              />
            )}
            <Button className="w-full" disabled={isSubmitting} type="submit">
              {isSubmitting ? 'Đang khởi tạo...' : 'Tạo tài khoản khách hàng'}
            </Button>
          </form>
          <p className="mt-6 text-sm text-muted">
            Đã có tài khoản?{' '}
            <Link className="font-bold text-walnut" to="/customer/login">
              Quay lại đăng nhập
            </Link>
          </p>
        </section>
      </div>
    </div>
  )
}
