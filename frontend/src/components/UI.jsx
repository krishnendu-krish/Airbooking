import { AlertCircle, CheckCircle2, LoaderCircle, Plane, Search, ArrowUpRight, Clock3, Armchair, MapPin } from 'lucide-react'
import { Link } from 'react-router-dom'
import { dateTime, duration, localDateInput, money, statusLabel } from '../utils/format'

export function Button({ children, variant = 'primary', className = '', loading = false, ...props }) {
  return <button className={`button button-${variant} ${className}`} disabled={loading || props.disabled} {...props}>{loading && <LoaderCircle className="spin" size={17} />}{children}</button>
}
export function Field({ label, hint, className = '', ...props }) {
  return <label className={`field ${className}`}><span>{label}</span><input {...props} />{hint && <small>{hint}</small>}</label>
}
export function SelectField({ label, children, className = '', ...props }) {
  return <label className={`field ${className}`}><span>{label}</span><select {...props}>{children}</select></label>
}
export function PageTitle({ eyebrow, title, description, action }) {
  return <div className="page-title"><div>{eyebrow && <div className="eyebrow">{eyebrow}</div>}<h1>{title}</h1>{description && <p>{description}</p>}</div>{action}</div>
}
export function EmptyState({ icon: Icon = Plane, title, children, action }) {
  return <div className="empty-state"><span className="empty-icon"><Icon size={23} /></span><h3>{title}</h3>{children && <p>{children}</p>}{action}</div>
}
export function LoadingState({ label = 'Loading your travel details…' }) {
  return <div className="loading-state"><LoaderCircle className="spin" size={22} /><span>{label}</span></div>
}
export function Toast({ toast }) {
  if (!toast) return null
  const Icon = toast.type === 'error' ? AlertCircle : CheckCircle2
  return <div className={`toast toast-${toast.type}`} role="status"><Icon size={19} />{toast.message}</div>
}
export function StatusPill({ status }) {
  const slug = (status || 'unknown').toLowerCase().replaceAll('_', '-')
  return <span className={`status-pill status-${slug}`}>{statusLabel(status)}</span>
}
export function FlightCard({ flight, onBook = true, passengers = 1 }) {
  const departure = new Date(flight.departure_at)
  const arrival = new Date(flight.arrival_at)
  return <article className="flight-card">
    <div className="flight-brand"><span className="airline-mark"><Plane size={17} /></span><div><b>{flight.airline}</b><small>{flight.flight_number}</small></div></div>
    <div className="flight-route"><div><strong>{departure.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}</strong><b>{flight.departure_airport}</b><small>{dateTime(flight.departure_at, { dateStyle: undefined, timeStyle: undefined })}</small></div><div className="route-line"><span /><small><Clock3 size={12} /> {duration(flight.departure_at, flight.arrival_at)}</small><span /></div><div><strong>{arrival.toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}</strong><b>{flight.arrival_airport}</b><small>{dateTime(flight.arrival_at, { dateStyle: undefined, timeStyle: undefined })}</small></div></div>
    <div className="flight-info"><StatusPill status={flight.status} /><span><Armchair size={14} /> {flight.available_seats} seats</span></div>
    <div className="flight-price"><small>From</small><strong>{money(flight.ticket_price)}</strong><div className="flight-actions"><Link className="text-link" to={`/flights/${flight.id}`}>Details <ArrowUpRight size={14} /></Link>{onBook && <Link className="button button-primary button-sm" to={`/booking/${flight.id}?seats=${passengers}`}>Book</Link>}</div></div>
  </article>
}
export function FlightSearchForm({ values, onChange, onSubmit, loading = false, compact = false }) {
  return <form className={`search-form ${compact ? 'search-form-compact' : ''}`} onSubmit={onSubmit}>
    <label className="search-field"><MapPin size={18} /><span><small>From</small><input aria-label="Departure airport" placeholder="e.g. DEL" maxLength="10" required value={values.departure_airport} onChange={(e) => onChange('departure_airport', e.target.value.toUpperCase())} /></span></label>
    <span className="search-divider" />
    <label className="search-field"><MapPin size={18} /><span><small>To</small><input aria-label="Arrival airport" placeholder="e.g. BOM" maxLength="10" required value={values.arrival_airport} onChange={(e) => onChange('arrival_airport', e.target.value.toUpperCase())} /></span></label>
    <span className="search-divider" />
    <label className="search-field"><span className="search-date-icon">▦</span><span><small>Departure</small><input aria-label="Departure date" type="date" min={localDateInput()} required value={values.date} onChange={(e) => onChange('date', e.target.value)} /></span></label>
    <span className="search-divider" />
    <label className="search-field passenger-field"><span className="search-date-icon">♙</span><span><small>Passengers</small><select aria-label="Number of passengers" value={values.passengers} onChange={(e) => onChange('passengers', e.target.value)}>{[1, 2, 3, 4, 5, 6, 7, 8, 9].map((n) => <option key={n} value={n}>{n} {n === 1 ? 'traveller' : 'travellers'}</option>)}</select></span></label>
    <Button loading={loading} type="submit" className="search-submit"><Search size={17} /> Search</Button>
  </form>
}
