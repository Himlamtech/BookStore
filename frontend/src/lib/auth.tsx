/* eslint-disable react-refresh/only-export-components */
import {
  createContext,
  useContext,
  useEffect,
  useState,
  type ReactNode,
} from 'react'
import { authApi } from './api'
import type { Account, AuthResponse, Role } from './types'

const AUTH_STORAGE_KEY = 'modern-curator-auth-token'

export type AuthLane = 'customer' | 'admin'

type AuthContextValue = {
  token: string | null
  account: Account | null
  isLoading: boolean
  isAuthenticated: boolean
  login: (payload: { email: string; password: string }) => Promise<AuthResponse>
  registerCustomer: (payload: {
    name: string
    email: string
    password: string
  }) => Promise<AuthResponse>
  logout: () => void
}

const AuthContext = createContext<AuthContextValue | null>(null)

const readStoredToken = () => window.localStorage.getItem(AUTH_STORAGE_KEY)

const writeStoredToken = (token: string | null) => {
  if (!token) {
    window.localStorage.removeItem(AUTH_STORAGE_KEY)
    return
  }
  window.localStorage.setItem(AUTH_STORAGE_KEY, token)
}

export const laneLoginPath = (lane: AuthLane) =>
  lane === 'admin' ? '/admin/login' : '/customer/login'

export const roleLane = (role: Role | undefined): AuthLane =>
  role === 'STAFF' || role === 'MANAGER' ? 'admin' : 'customer'

export const roleHome = (role: Role | undefined) => {
  switch (role) {
    case 'CUSTOMER':
      return '/customer'
    case 'STAFF':
      return '/admin/staff'
    case 'MANAGER':
      return '/admin/manager'
    default:
      return '/'
  }
}

export const isRoleAllowedInLane = (role: Role | undefined, lane: AuthLane) => {
  if (lane === 'customer') {
    return role === 'CUSTOMER'
  }
  return role === 'STAFF' || role === 'MANAGER'
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [token, setToken] = useState<string | null>(readStoredToken())
  const [account, setAccount] = useState<Account | null>(null)
  const [isLoading, setIsLoading] = useState(true)

  useEffect(() => {
    let active = true

    const syncSession = async () => {
      if (!token) {
        if (active) {
          setAccount(null)
          setIsLoading(false)
        }
        return
      }

      if (active) {
        setIsLoading(true)
      }

      try {
        const nextAccount = await authApi.me(token)
        if (active) {
          setAccount(nextAccount)
        }
      } catch {
        writeStoredToken(null)
        if (active) {
          setToken(null)
          setAccount(null)
        }
      } finally {
        if (active) {
          setIsLoading(false)
        }
      }
    }

    void syncSession()

    return () => {
      active = false
    }
  }, [token])

  const applySession = (response: AuthResponse) => {
    writeStoredToken(response.token)
    setToken(response.token)
    setAccount(response.account)
    setIsLoading(false)
    return response
  }

  const login = async (payload: { email: string; password: string }) =>
    applySession(await authApi.login(payload))

  const registerCustomer = async (payload: {
    name: string
    email: string
    password: string
  }) => applySession(await authApi.registerCustomer(payload))

  const logout = () => {
    writeStoredToken(null)
    setToken(null)
    setAccount(null)
    setIsLoading(false)
  }

  return (
    <AuthContext.Provider
      value={{
        token,
        account,
        isLoading,
        isAuthenticated: !!token && !!account,
        login,
        registerCustomer,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  )
}

export const useAuth = () => {
  const context = useContext(AuthContext)
  if (!context) {
    throw new Error('useAuth must be used inside AuthProvider')
  }
  return context
}
