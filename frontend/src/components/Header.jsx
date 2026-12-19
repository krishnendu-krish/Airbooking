import { useState } from 'react'
import { Link, NavLink, useNavigate } from 'react-router-dom'
import { Menu, Plane, X } from 'lucide-react'
import { useAuth } from '../context/AuthContext'
export default function Header() {
  const { user, logout } = useAuth(); const [open, setOpen] = useState(false); const navigate = useNavigate()
  const admin = user?.role === 'ADMIN'
  const signOut = () => { logout(); setOpen(false); navigate('/') }
  return <header className="site-header"><div className="header-inner">
    <Link to="/" className="brand"><span className="brand-icon"><Plane size={19} fill="currentColor" /></span><span>airbooking<span className="brand-dot">.</span><small>TRAVEL WITH EASE</small></span></Link>
    <button className="mobile-menu" aria-label={open ? 'Close navigation' : 'Open navigation'} onClick={() => setOpen(!open)}>{open ? <X /> : <Menu />}</button>
    <nav className={open ? 'main-nav nav-open' : 'main-nav'}>
      {!admin && <><NavLink to="/" onClick={() => setOpen(false)}>Discover</NavLink>{user && <><NavLink to="/flights/search" onClick={() => setOpen(false)}>Find flights</NavLink><NavLink to="/trips" onClick={() => setOpen(false)}>My trips</NavLink></>}</>}
      {admin && <><NavLink to="/admin">Overview</NavLink><NavLink to="/admin/users">User approvals</NavLink><NavLink to="/admin/flights">Flights</NavLink><NavLink to="/admin/stats">Reports</NavLink></>}
      <div className="nav-account">{user ? <><Link className="nav-profile" to={admin ? '/admin' : '/profile'}><span className="avatar">{user.full_name?.[0]?.toUpperCase() || 'A'}</span><span>{user.full_name?.split(' ')[0]}</span></Link><button className="nav-signout" onClick={signOut}>Sign out</button></> : <><Link to="/auth/login" className="nav-login">Sign in</Link><Link to="/auth/register" className="button button-primary button-sm">Create account</Link></>}</div>
    </nav>
  </div></header>
}
