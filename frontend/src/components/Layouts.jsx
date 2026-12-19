import { Outlet } from 'react-router-dom'
import { Compass, Headphones, LockKeyhole, Plane, ShieldCheck } from 'lucide-react'
import Header from './Header'

export function PublicLayout() { return <><Header /><main><Outlet /></main><footer className="site-footer"><div className="footer-inner"><span className="brand footer-brand"><span className="brand-icon"><Plane size={17} /></span><span>airbooking<span className="brand-dot">.</span></span></span><span>Made for the journeys that matter.</span><span>© 2026 AirBooking</span></div></footer></> }
export function UserLayout() { return <><Header /><main className="workspace"><Outlet /></main><footer className="workspace-footer"><span><LockKeyhole size={13} /> Your journey, securely managed</span><span>AirBooking support <Headphones size={14} /></span></footer></> }
export function AdminLayout() { return <><Header /><main className="workspace admin-workspace"><div className="admin-banner"><span><ShieldCheck size={17} /> ADMIN CONSOLE</span><span>Manage your AirBooking platform</span></div><Outlet /></main><footer className="workspace-footer"><span><Compass size={14} /> AirBooking operations</span><span>Authorized access only</span></footer></> }
