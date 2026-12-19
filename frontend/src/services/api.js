import axios from 'axios'

const baseURL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000').replace(/\/$/, '')
export const api = axios.create({ baseURL, headers: { 'Content-Type': 'application/json' } })

let accessToken = sessionStorage.getItem('airbooking.access')
let refreshToken = sessionStorage.getItem('airbooking.refresh')
let refreshPromise

export function setTokens(tokens = {}) {
  accessToken = tokens.access || null
  refreshToken = tokens.refresh || refreshToken
  if (accessToken) sessionStorage.setItem('airbooking.access', accessToken)
  else sessionStorage.removeItem('airbooking.access')
  if (tokens.refresh) sessionStorage.setItem('airbooking.refresh', tokens.refresh)
}
export function clearTokens() {
  accessToken = null; refreshToken = null
  sessionStorage.removeItem('airbooking.access'); sessionStorage.removeItem('airbooking.refresh')
}
api.interceptors.request.use((config) => {
  if (accessToken) config.headers.Authorization = `Bearer ${accessToken}`
  return config
})
api.interceptors.response.use((response) => response, async (error) => {
  const original = error.config
  if (error.response?.status === 401 && original && !original._retried && refreshToken && !original.url?.includes('/api/auth/token/refresh/')) {
    original._retried = true
    try {
      refreshPromise ||= axios.post(`${baseURL}/api/auth/token/refresh/`, { refresh: refreshToken })
        .then(({ data }) => { setTokens({ access: data.access, refresh: data.refresh }); return data.access })
        .finally(() => { refreshPromise = null })
      const token = await refreshPromise
      original.headers.Authorization = `Bearer ${token}`
      return api(original)
    } catch (refreshError) { clearTokens(); window.dispatchEvent(new Event('airbooking:session-expired')); throw refreshError }
  }
  throw error
})

export const authApi = {
  register: (body) => api.post('/api/auth/register/', body),
  login: (body) => api.post('/api/auth/login/', body),
  profile: () => api.get('/api/auth/profile/'),
}
export const flightsApi = {
  search: (params) => api.get('/api/flights/search/', { params }),
  detail: (id) => api.get(`/api/flights/${id}/`),
  status: (id) => api.get(`/api/flights/${id}/status/`),
}
export const bookingsApi = {
  list: () => api.get('/api/bookings/'),
  detail: (id) => api.get(`/api/bookings/${id}/`),
  create: (body) => api.post('/api/bookings/', body),
  cancel: (id) => api.delete(`/api/bookings/${id}/`),
}
export const adminApi = {
  pendingUsers: () => api.get('/api/admin/users/pending/'),
  users: (approvalStatus) => api.get('/api/admin/users/', { params: approvalStatus ? { approval_status: approvalStatus } : {} }),
  updateUser: (id, body) => api.patch(`/api/admin/users/${id}/`, body),
  approve: (id) => api.post(`/api/admin/users/${id}/approve/`),
  reject: (id) => api.post(`/api/admin/users/${id}/reject/`),
  flights: () => api.get('/api/admin/flights/'),
  createFlight: (body) => api.post('/api/admin/flights/', body),
  updateFlight: (id, body) => api.put(`/api/admin/flights/${id}/`, body),
  updateFlightStatus: (id, status) => api.put(`/api/admin/flights/${id}/status/`, { status }),
  stats: () => api.get('/api/admin/bookings/stats/'),
}

export function responseItems(data) {
  if (Array.isArray(data)) return data
  if (Array.isArray(data?.results)) return data.results
  return []
}
export async function allPages(firstRequest) {
  let response = await firstRequest
  const items = []
  let page = response.data
  if (Array.isArray(page)) return page
  items.push(...(page?.results || []))
  while (page?.next) {
    response = await api.get(page.next)
    page = response.data
    items.push(...(page?.results || []))
  }
  return items
}
export function errorMessage(error, fallback = 'Something went wrong. Please try again.') {
  const data = error?.response?.data
  if (typeof data?.detail === 'string') return data.detail
  if (typeof data === 'string') return data
  if (data && typeof data === 'object') {
    const first = Object.values(data).flat(Infinity).find((value) => typeof value === 'string')
    if (first) return first
  }
  return error?.message?.includes('Network Error') ? 'Could not connect to AirBooking. Check that the backend is running and VITE_API_BASE_URL is correct.' : fallback
}
