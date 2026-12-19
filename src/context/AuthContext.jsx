import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { authApi, clearTokens, setTokens } from '../services/api'

const AuthContext = createContext(null)
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(Boolean(sessionStorage.getItem('airbooking.access')))
  const logout = useCallback(() => { clearTokens(); setUser(null) }, [])
  const refreshProfile = useCallback(async () => {
    const { data } = await authApi.profile(); setUser(data); return data
  }, [])
  useEffect(() => {
    const expired = () => { setUser(null); setLoading(false) }
    window.addEventListener('airbooking:session-expired', expired)
    if (sessionStorage.getItem('airbooking.access')) refreshProfile().catch(logout).finally(() => setLoading(false))
    return () => window.removeEventListener('airbooking:session-expired', expired)
  }, [logout, refreshProfile])
  const login = async (credentials) => {
    const { data } = await authApi.login(credentials)
    setTokens(data)
    const profile = await refreshProfile()
    return profile
  }
  const value = useMemo(() => ({ user, loading, login, logout, refreshProfile, setUser }), [user, loading, logout, refreshProfile])
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}
export function useAuth() { return useContext(AuthContext) }
