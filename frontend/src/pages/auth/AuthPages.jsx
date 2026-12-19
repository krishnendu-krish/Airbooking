import { useState } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router-dom'
import { ArrowLeft, ArrowRight, Check, CircleHelp, LockKeyhole, Plane, ShieldCheck } from 'lucide-react'
import { authApi, errorMessage } from '../../services/api'
import { useAuth } from '../../context/AuthContext'
import { Button, Field } from '../../components/UI'

function AuthFrame({ eyebrow, title, description, children, alternate, kind = 'login' }) {
  return <div className="auth-shell"><section className="auth-panel"><Link to="/" className="auth-back"><ArrowLeft size={16} /> Back to AirBooking</Link><div className="auth-mark"><span className="brand-icon"><Plane size={20} fill="currentColor" /></span><span>airbooking<span className="brand-dot">.</span></span></div><div className="auth-intro"><div className="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{description}</p></div>{children}<div className="auth-alternate">{alternate}</div><div className="auth-secure"><LockKeyhole size={14} /> Your information is encrypted and secure</div></section><aside className={`auth-aside auth-aside-${kind}`}><div className="auth-aside-shape shape-one" /><div className="auth-aside-shape shape-two" /><div className="auth-aside-top"><span>✳ &nbsp; MADE FOR YOUR NEXT</span><span>EST. FOR THE CURIOUS</span></div><div className="auth-aside-main"><div className="auth-quote-mark">“</div><h2>Travel is the<br />beginning of<br /><span>every good story.</span></h2><p>We'll take care of the details.<br />You just bring your sense of wonder.</p><div className="auth-aside-signature"><i /><span>THE AIRBOOKING PROMISE</span></div></div><div className="auth-aside-bottom"><span><ShieldCheck size={15} /> A little more peace of mind</span><span>01 — 03</span></div><span className="auth-plane"><Plane size={98} /></span></aside></div>
}

export function LoginPage() {
  const { user, login } = useAuth(); const navigate = useNavigate(); const location = useLocation()
  const [form, setForm] = useState({ email: '', password: '' }); const [error, setError] = useState(''); const [loading, setLoading] = useState(false)
  if (user) return <Navigate to={user.role === 'ADMIN' ? '/admin' : '/app'} replace />
  const submit = async (event) => {
    event.preventDefault(); setError(''); setLoading(true)
    try { const profile = await login(form); navigate(location.state?.from?.pathname || (profile.role === 'ADMIN' ? '/admin' : '/app'), { replace: true }) }
    catch (reason) { const message = errorMessage(reason, 'We could not sign you in. Check your details and try again.'); const lower = message.toLowerCase(); if (lower.includes('pending')) navigate('/auth/pending'); else if (lower.includes('reject')) navigate('/auth/rejected'); else setError(message) }
    finally { setLoading(false) }
  }
  return <AuthFrame kind="login" eyebrow="WELCOME BACK" title="Good to see you." description="Sign in and pick up right where your next adventure begins." alternate={<>New around here? <Link to="/auth/register">Create an account <ArrowRight size={14} /></Link></>}>
    <form onSubmit={submit} className="auth-form"><Field label="Email address" type="email" autoComplete="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="you@example.com" /><Field label="Password" type="password" autoComplete="current-password" required value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} placeholder="Enter your password" />{error && <div className="form-error" role="alert"><CircleHelp size={16} />{error}</div>}<Button loading={loading} className="button-wide" type="submit">Sign in to AirBooking <ArrowRight size={17} /></Button></form>
  </AuthFrame>
}

export function RegisterPage() {
  const { user } = useAuth(); const navigate = useNavigate()
  const [form, setForm] = useState({ full_name: '', email: '', password: '', confirm: '' }); const [error, setError] = useState(''); const [loading, setLoading] = useState(false)
  if (user) return <Navigate to={user.role === 'ADMIN' ? '/admin' : '/app'} replace />
  const submit = async (event) => {
    event.preventDefault(); setError('')
    if (form.password !== form.confirm) { setError('Your passwords do not match.'); return }
    if (form.password.length < 8) { setError('Choose a password with at least 8 characters.'); return }
    setLoading(true)
    try { await authApi.register({ full_name: form.full_name.trim(), email: form.email.trim(), password: form.password }); navigate('/auth/pending', { replace: true, state: { newlyRegistered: true } }) }
    catch (reason) { setError(errorMessage(reason, 'We could not create your account. Please try again.')) }
    finally { setLoading(false) }
  }
  return <AuthFrame kind="register" eyebrow="YOUR JOURNEY STARTS HERE" title="Let's get you going." description="Create your account. We’ll take it from here." alternate={<>Already have an account? <Link to="/auth/login">Sign in <ArrowRight size={14} /></Link></>}>
    <form onSubmit={submit} className="auth-form"><Field label="Full name" autoComplete="name" required maxLength={200} value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} placeholder="As it appears on your ID" /><Field label="Email address" type="email" autoComplete="email" required value={form.email} onChange={(e) => setForm({ ...form, email: e.target.value })} placeholder="you@example.com" /><Field label="Create password" type="password" autoComplete="new-password" minLength={8} required hint="Use at least 8 characters." value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} placeholder="At least 8 characters" /><Field label="Confirm password" type="password" autoComplete="new-password" required value={form.confirm} onChange={(e) => setForm({ ...form, confirm: e.target.value })} placeholder="Type it one more time" />{error && <div className="form-error" role="alert"><CircleHelp size={16} />{error}</div>}<Button loading={loading} className="button-wide" type="submit">Create your account <ArrowRight size={17} /></Button><div className="auth-consent"><Check size={14} /> By continuing, you agree to our terms and privacy policy.</div></form>
  </AuthFrame>
}

export function ApprovalPage({ rejected = false }) {
  const navigate = useNavigate(); const location = useLocation()
  return <div className="approval-page"><div className={`approval-card ${rejected ? 'approval-rejected' : ''}`}><div className="approval-orbit"><span>{rejected ? '!' : <ShieldCheck size={30} />}</span></div><div className="eyebrow">{rejected ? 'ACCOUNT UPDATE' : 'ONE QUICK STEP'}</div><h1>{rejected ? 'We’re sorry, your account wasn’t approved.' : location.state?.newlyRegistered ? 'Your request is on its way.' : 'Your account is waiting for approval.'}</h1><p>{rejected ? 'Your registration was not approved by an administrator. If you believe this is a mistake, please contact our support team.' : 'An AirBooking administrator needs to review your registration. We’ll email you when your account is approved.'}</p><div className="approval-steps"><span className="step-done"><i><Check size={13} /></i><b>Registration received</b></span><span className="step-line" /><span className={rejected ? 'step-rejected' : 'step-current'}><i>{rejected ? '!' : '2'}</i><b>{rejected ? 'Not approved' : 'Admin review'}</b></span><span className="step-line" /><span><i>3</i><b>Start exploring</b></span></div><div className="approval-actions">{rejected ? <button className="button button-primary" onClick={() => navigate('/')}>Back to home <ArrowRight size={16} /></button> : <button className="button button-outline" onClick={() => navigate('/auth/login')}>Try signing in <ArrowRight size={16} /></button>}<Link to="/auth/login">Sign in later</Link></div></div></div>
}
