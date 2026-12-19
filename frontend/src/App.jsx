import { Navigate, Route, Routes } from 'react-router-dom'
import { AdminLayout, PublicLayout, UserLayout } from './components/Layouts'
import ProtectedRoute from './routes/ProtectedRoute'
import HomePage from './pages/HomePage'
import { ApprovalPage, LoginPage, RegisterPage } from './pages/auth/AuthPages'
import { BookingReviewPage, CheckoutPage, ConfirmationPage, DashboardPage, FlightDetailPage, FlightSearchPage, FlightStatusPage, MyTripsPage, ProfilePage, TripDetailPage } from './pages/user/TravelPages'
import { AdminFlightFormPage, AdminFlightsPage, AdminOverviewPage, AdminStatsPage } from './pages/admin/AdminPages'
import UserManagementPage from './pages/admin/UserManagementPage'

export default function App() {
  return <Routes>
    <Route element={<PublicLayout />}>
      <Route index element={<HomePage />} />
      <Route path="auth/login" element={<LoginPage />} />
      <Route path="auth/register" element={<RegisterPage />} />
      <Route path="auth/pending" element={<ApprovalPage />} />
      <Route path="auth/rejected" element={<ApprovalPage rejected />} />
    </Route>
    <Route element={<ProtectedRoute />}>
      <Route element={<UserLayout />}>
        <Route path="app" element={<DashboardPage />} />
        <Route path="flights/search" element={<FlightSearchPage />} />
        <Route path="flights/:id" element={<FlightDetailPage />} />
        <Route path="booking/:flightId" element={<BookingReviewPage />} />
        <Route path="checkout/:flightId" element={<CheckoutPage />} />
        <Route path="booking/confirmed/:bookingId" element={<ConfirmationPage />} />
        <Route path="trips" element={<MyTripsPage />} />
        <Route path="trips/:id" element={<TripDetailPage />} />
        <Route path="status/:flightId" element={<FlightStatusPage />} />
        <Route path="profile" element={<ProfilePage />} />
      </Route>
    </Route>
    <Route element={<ProtectedRoute admin />}>
      <Route element={<AdminLayout />}>
        <Route path="admin" element={<AdminOverviewPage />} />
        <Route path="admin/users" element={<UserManagementPage />} />
        <Route path="admin/flights" element={<AdminFlightsPage />} />
        <Route path="admin/flights/new" element={<AdminFlightFormPage />} />
        <Route path="admin/flights/:id/edit" element={<AdminFlightFormPage />} />
        <Route path="admin/stats" element={<AdminStatsPage />} />
      </Route>
    </Route>
    <Route path="*" element={<Navigate to="/" replace />} />
  </Routes>
}
