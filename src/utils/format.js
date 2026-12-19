export const money = (amount) => new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 }).format(Number(amount || 0))
export const dateTime = (value, options = {}) => value ? new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short', ...options }).format(new Date(value)) : '—'
export const dateOnly = (value) => value ? new Intl.DateTimeFormat('en-IN', { dateStyle: 'long' }).format(new Date(value)) : '—'
export function duration(from, to) {
  if (!from || !to) return '—'
  const minutes = Math.max(0, Math.round((new Date(to) - new Date(from)) / 60000))
  return `${Math.floor(minutes / 60)}h ${minutes % 60}m`
}
export function statusLabel(status = '') { return status.toLowerCase().replaceAll('_', ' ').replace(/\b\w/g, (char) => char.toUpperCase()) }
export function localDateInput(offset = 0) { const date = new Date(); date.setDate(date.getDate() + offset); const year = date.getFullYear(); const month = String(date.getMonth() + 1).padStart(2, '0'); const day = String(date.getDate()).padStart(2, '0'); return `${year}-${month}-${day}` }
