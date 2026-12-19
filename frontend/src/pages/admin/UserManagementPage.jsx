import { useCallback, useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import { ArrowRight, BadgeCheck, CircleHelp, RefreshCw, ShieldCheck, UserRoundCheck, UserRoundX } from 'lucide-react'
import { Button, EmptyState, LoadingState, PageTitle, StatusPill } from '../../components/UI'
import { adminApi, allPages, errorMessage } from '../../services/api'
import { dateTime } from '../../utils/format'
import { useToast } from '../../hooks/useToast'

const tabs = [
  { label: 'Pending', value: 'PENDING' },
  { label: 'Approved', value: 'APPROVED' },
  { label: 'Rejected', value: 'REJECTED' },
]

export default function UserManagementPage() {
  const [search, setSearch] = useSearchParams()
  const requested = search.get('status')?.toUpperCase()
  const status = tabs.some((tab) => tab.value === requested) ? requested : 'PENDING'
  const [users, setUsers] = useState([]); const [loading, setLoading] = useState(true); const [error, setError] = useState(''); const [busyId, setBusyId] = useState(null)
  const { toast, showToast } = useToast()
  const load = useCallback(async () => { setLoading(true); setError(''); try { setUsers(await allPages(adminApi.users(status))) } catch (reason) { setError(errorMessage(reason)) } finally { setLoading(false) } }, [status])
  useEffect(() => { load() }, [load])
  const selectTab = (value) => setSearch(value === 'PENDING' ? {} : { status: value })
  const review = async (user, action) => {
    setBusyId(user.id); setError('')
    try {
      const { data } = await adminApi[action](user.id)
      setUsers((current) => current.filter((entry) => entry.id !== user.id))
      const mailWasNotQueued=action==='approve'&&data.activation_email_queued===false
      showToast(mailWasNotQueued?`${user.full_name} approved. Email not queued; check Redis/Celery.`:`${user.full_name} ${action==='approve'?'approved':'rejected'}.`,mailWasNotQueued?'error':'success')
    } catch (reason) { setError(errorMessage(reason, 'Could not update this registration.')) }
    finally { setBusyId(null) }
  }
  const toggleActive = async (user) => {
    setBusyId(user.id); setError('')
    try {
      const is_active = !user.is_active
      await adminApi.updateUser(user.id, { is_active })
      setUsers((current) => current.map((entry) => entry.id === user.id ? { ...entry, is_active } : entry))
      showToast(`${user.full_name} ${is_active ? 'activated' : 'deactivated'}.`)
    } catch (reason) { setError(errorMessage(reason, 'Could not update this account.')) }
    finally { setBusyId(null) }
  }
  return <>
    <PageTitle eyebrow="USER MANAGEMENT" title="A warm welcome starts here." description="Review registrations and manage traveller account access." action={<Button variant="outline" onClick={load}><RefreshCw size={15} /> Refresh</Button>} />
    <div className="users-tabs" role="tablist" aria-label="User approval status">{tabs.map((tab) => <button type="button" role="tab" aria-selected={status === tab.value} className={`users-tab ${status === tab.value ? 'users-tab-active' : ''}`} key={tab.value} onClick={() => selectTab(tab.value)}>{tab.label}</button>)}</div>
    {error && <div className="inline-error"><CircleHelp size={17} />{error}</div>}
    <section className="card users-table-card">
      {loading ? <LoadingState label="Loading user accounts…" /> : users.length ? <div className="table-scroll"><table><thead><tr><th>TRAVELLER</th><th>REGISTERED</th><th>APPROVAL</th><th>ACCOUNT</th><th className="th-actions">{status === 'PENDING' ? 'REVIEW' : 'MANAGE'}</th></tr></thead><tbody>{users.map((user) => <tr key={user.id}>
        <td><span className="table-user"><span className="avatar">{user.full_name?.[0]?.toUpperCase()}</span><span><b>{user.full_name}</b><small>{user.email}</small></span></span></td>
        <td>{dateTime(user.created_at, { dateStyle: 'medium', timeStyle: undefined })}</td><td><StatusPill status={user.approval_status} /></td><td><span className={`status-pill ${user.is_active ? 'status-approved' : 'status-cancelled'}`}>{user.is_active ? 'Active' : 'Inactive'}</span></td>
        <td><div className="table-actions">{status === 'PENDING' ? <><Button variant="outline-success" loading={busyId === user.id} disabled={Boolean(busyId)} onClick={() => review(user, 'approve')}><BadgeCheck size={14} /> Approve</Button><Button variant="outline-danger" disabled={Boolean(busyId)} onClick={() => review(user, 'reject')}><UserRoundX size={14} /> Reject</Button></> : <Button variant={user.is_active ? 'outline-danger' : 'outline-success'} loading={busyId === user.id} disabled={Boolean(busyId)} onClick={() => toggleActive(user)}>{user.is_active ? <><UserRoundX size={14} /> Deactivate</> : <><UserRoundCheck size={14} /> Reactivate</>}</Button>}</div></td>
      </tr>)}</tbody></table></div> : <EmptyState icon={status === 'PENDING' ? BadgeCheck : ShieldCheck} title={status === 'PENDING' ? 'You’re all caught up' : `No ${status.toLowerCase()} accounts`} action={status !== 'PENDING' ? <Link to="/admin/users" className="text-link">Review pending registrations <ArrowRight size={14} /></Link> : undefined}>{status === 'PENDING' ? 'There are no pending registration requests.' : 'Accounts with this approval status will appear here.'}</EmptyState>}
    </section>
    <div className="backend-limit"><ShieldCheck size={16} /><p>Approval actions use the dedicated approve/reject endpoints. Account activation changes only `is_active`; it does not change approval status.</p></div>
    {toast && <div className={`toast toast-${toast.type}`}><BadgeCheck size={18} />{toast.message}</div>}
  </>
}
