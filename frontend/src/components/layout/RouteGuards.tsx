import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { laneLoginPath, type AuthLane, roleHome, useAuth } from '../../lib/auth'
import { LoadingScreen } from '../ui/LoadingScreen'

export function GuestOnlyRoute({ lane: _lane }: { lane: AuthLane }) {
  const { account, isLoading } = useAuth()
  void _lane

  if (isLoading) {
    return <LoadingScreen />
  }

  if (account) {
    return <Navigate replace to={roleHome(account.role)} />
  }

  return <Outlet />
}

export function ProtectedRoute({
  roles,
  lane,
}: {
  roles: Array<'CUSTOMER' | 'STAFF' | 'MANAGER'>
  lane: AuthLane
}) {
  const { account, isLoading } = useAuth()
  const location = useLocation()

  if (isLoading) {
    return <LoadingScreen />
  }

  if (!account) {
    return (
      <Navigate
        replace
        to={`${laneLoginPath(lane)}?next=${encodeURIComponent(location.pathname + location.search)}`}
      />
    )
  }

  if (account.role === 'SYSTEM' || !roles.includes(account.role)) {
    return <Navigate replace to={roleHome(account.role)} />
  }

  return <Outlet />
}
