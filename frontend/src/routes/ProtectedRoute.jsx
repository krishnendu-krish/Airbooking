import { Navigate, Outlet, useLocation } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { LoadingState } from '../components/UI'
export default function ProtectedRoute({ admin = false }) {
  const { user, loading } = useAuth(); const location = useLocation()
  if (loading) return <LoadingState label="Restoring your session…" />
  if (!user) return <Navigate to="/auth/login" replace state={{ from: location }} />
  if (user.approval_status === 'PENDING') return <Navigate to="/auth/pending" replace />
  if (user.approval_status === 'REJECTED') return <Navigate to="/auth/rejected" replace />
  if (admin && user.role !== 'ADMIN') return <Navigate to="/app" replace />
  if (!admin && user.role === 'ADMIN') return <Navigate to="/admin" replace />
  return <Outlet />
}
