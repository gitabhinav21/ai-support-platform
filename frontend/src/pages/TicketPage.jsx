import { useState, useEffect } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import api from '../api/index.js'
import useStore from '../store/useStore.js'

export default function TicketPage() {
  const navigate = useNavigate()
  const { isAuthenticated, user, logout } = useStore()
  const [tickets, setTickets] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    if (!isAuthenticated) navigate('/login')
  }, [isAuthenticated, navigate])

  useEffect(() => {
    fetchTickets()
  }, [])

  const fetchTickets = async () => {
    try {
      const response = await api.get('/tickets')
      setTickets(response.data)
    } catch (err) {
      setError('Failed to load tickets')
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  const statusColors = {
    open: '#3b82f6',
    in_progress: '#f59e0b',
    resolved: '#10b981',
    closed: '#6b7280'
  }

  const priorityColors = {
    low: '#10b981',
    medium: '#f59e0b',
    high: '#ef4444',
    urgent: '#dc2626'
  }

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <div style={styles.headerLeft}>
          <span style={styles.logo}>🤖</span>
          <div>
            <h1 style={styles.headerTitle}>AI Support</h1>
            <p style={styles.headerSub}>My Tickets</p>
          </div>
        </div>
        <div style={styles.headerRight}>
          <Link to="/chat" style={styles.navLink}>💬 Chat</Link>
          <span style={styles.userName}>👤 {user?.full_name || 'User'}</span>
          <button onClick={handleLogout} style={styles.logoutBtn}>Logout</button>
        </div>
      </div>

      {/* Content */}
      <div style={styles.content}>
        <div style={styles.pageHeader}>
          <h2 style={styles.pageTitle}>My Support Tickets</h2>
          <p style={styles.pageSubtitle}>Track the status of your support requests</p>
        </div>

        {loading && (
          <div style={styles.centered}>
            <p style={styles.loadingText}>Loading tickets...</p>
          </div>
        )}

        {error && (
          <div style={styles.errorBox}>{error}</div>
        )}

        {!loading && tickets.length === 0 && (
          <div style={styles.emptyState}>
            <p style={styles.emptyIcon}>🎉</p>
            <h3 style={styles.emptyTitle}>No tickets yet!</h3>
            <p style={styles.emptySubtitle}>You have no support tickets. Need help?</p>
            <Link to="/chat" style={styles.chatButton}>Start a conversation</Link>
          </div>
        )}

        <div style={styles.ticketGrid}>
          {tickets.map((ticket) => (
            <div key={ticket.id} style={styles.ticketCard}>
              <div style={styles.ticketHeader}>
                <span style={styles.ticketNumber}>#{ticket.ticket_number}</span>
                <div style={styles.badges}>
                  <span style={{
                    ...styles.badge,
                    background: statusColors[ticket.status] || '#666'
                  }}>
                    {ticket.status.replace('_', ' ')}
                  </span>
                  <span style={{
                    ...styles.badge,
                    background: priorityColors[ticket.priority] || '#666'
                  }}>
                    {ticket.priority}
                  </span>
                </div>
              </div>
              <h3 style={styles.ticketTitle}>{ticket.title}</h3>
              <p style={styles.ticketDesc}>{ticket.description}</p>
              <p style={styles.ticketDate}>
                Created: {new Date(ticket.created_at).toLocaleDateString()}
              </p>
              {ticket.resolution && (
                <div style={styles.resolution}>
                  <strong>Resolution:</strong> {ticket.resolution}
                </div>
              )}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

const styles = {
  container: { display: 'flex', flexDirection: 'column', minHeight: '100vh', background: '#f0f2f5' },
  header: {
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    padding: '16px 24px', background: 'white', boxShadow: '0 2px 8px rgba(0,0,0,0.08)'
  },
  headerLeft: { display: 'flex', alignItems: 'center', gap: '12px' },
  logo: { fontSize: '32px' },
  headerTitle: { fontSize: '20px', fontWeight: '700', color: '#1a1a1a' },
  headerSub: { fontSize: '12px', color: '#666' },
  headerRight: { display: 'flex', alignItems: 'center', gap: '16px' },
  navLink: { color: '#667eea', textDecoration: 'none', fontWeight: '500', fontSize: '14px' },
  userName: { fontSize: '14px', color: '#444' },
  logoutBtn: {
    padding: '8px 16px', background: 'transparent',
    border: '1px solid #e5e7eb', borderRadius: '8px',
    cursor: 'pointer', fontSize: '14px', color: '#666'
  },
  content: { padding: '32px 24px', maxWidth: '900px', margin: '0 auto', width: '100%' },
  pageHeader: { marginBottom: '24px' },
  pageTitle: { fontSize: '24px', fontWeight: '700', color: '#1a1a1a' },
  pageSubtitle: { color: '#666', marginTop: '4px' },
  centered: { textAlign: 'center', padding: '40px' },
  loadingText: { color: '#666', fontSize: '16px' },
  errorBox: {
    background: '#fee2e2', color: '#dc2626',
    padding: '12px', borderRadius: '8px', marginBottom: '16px'
  },
  emptyState: { textAlign: 'center', padding: '60px 20px' },
  emptyIcon: { fontSize: '48px', marginBottom: '16px' },
  emptyTitle: { fontSize: '20px', fontWeight: '600', color: '#1a1a1a' },
  emptySubtitle: { color: '#666', marginTop: '8px', marginBottom: '24px' },
  chatButton: {
    padding: '12px 24px',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white', borderRadius: '8px', textDecoration: 'none',
    fontWeight: '600', fontSize: '15px'
  },
  ticketGrid: { display: 'flex', flexDirection: 'column', gap: '16px' },
  ticketCard: {
    background: 'white', borderRadius: '12px',
    padding: '20px', boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  ticketHeader: { display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '12px' },
  ticketNumber: { fontSize: '13px', color: '#666', fontWeight: '500' },
  badges: { display: 'flex', gap: '8px' },
  badge: {
    padding: '3px 10px', borderRadius: '10px',
    fontSize: '11px', color: 'white', fontWeight: '500'
  },
  ticketTitle: { fontSize: '16px', fontWeight: '600', color: '#1a1a1a', marginBottom: '8px' },
  ticketDesc: { fontSize: '14px', color: '#666', lineHeight: '1.5', marginBottom: '12px' },
  ticketDate: { fontSize: '12px', color: '#999' },
  resolution: {
    marginTop: '12px', padding: '10px 12px',
    background: '#f0fdf4', borderRadius: '8px',
    fontSize: '13px', color: '#166534'
  }
}