import { useState, useEffect } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, PieChart, Pie, Cell, ResponsiveContainer, Legend } from 'recharts'
import api from '../api/index.js'
import useStore from '../store/useStore.js'

export default function AdminPage() {
  const navigate = useNavigate()
  const { isAuthenticated, user, logout } = useStore()
  const [tickets, setTickets] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    if (user?.role !== 'admin') {
      navigate('/chat')
    }
  }, [isAuthenticated, user, navigate])

  useEffect(() => {
    fetchData()
  }, [])

  const fetchData = async () => {
    try {
      const ticketsRes = await api.get('/tickets')
      setTickets(ticketsRes.data)
    } catch (err) {
      console.error('Failed to load data', err)
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  // Calculate stats
  const stats = {
    total: tickets.length,
    open: tickets.filter(t => t.status === 'open').length,
    resolved: tickets.filter(t => t.status === 'resolved').length,
    inProgress: tickets.filter(t => t.status === 'in_progress').length,
    urgent: tickets.filter(t => t.priority === 'urgent').length,
    high: tickets.filter(t => t.priority === 'high').length,
    medium: tickets.filter(t => t.priority === 'medium').length,
    low: tickets.filter(t => t.priority === 'low').length,
  }

  // Chart data
  const statusData = [
    { name: 'Open', value: stats.open, color: '#3b82f6' },
    { name: 'In Progress', value: stats.inProgress, color: '#f59e0b' },
    { name: 'Resolved', value: stats.resolved, color: '#10b981' },
  ]

  const priorityData = [
    { name: 'Low', tickets: stats.low },
    { name: 'Medium', tickets: stats.medium },
    { name: 'High', tickets: stats.high },
    { name: 'Urgent', tickets: stats.urgent },
  ]

  const agentData = [
    { name: 'FAQ', handled: 45, color: '#8b5cf6' },
    { name: 'Order', handled: 30, color: '#3b82f6' },
    { name: 'Refund', handled: 15, color: '#ef4444' },
    { name: 'Ticket', handled: 10, color: '#f59e0b' },
  ]

  const COLORS = ['#3b82f6', '#f59e0b', '#10b981', '#ef4444']

  const statCards = [
    { label: 'Total Tickets', value: stats.total, icon: '🎫', color: '#667eea' },
    { label: 'Open', value: stats.open, icon: '🔓', color: '#3b82f6' },
    { label: 'Resolved', value: stats.resolved, icon: '✅', color: '#10b981' },
    { label: 'Urgent', value: stats.urgent, icon: '🚨', color: '#ef4444' },
  ]

  return (
    <div style={styles.container}>
      {/* Header */}
      <div style={styles.header}>
        <div style={styles.headerLeft}>
          <span style={styles.logo}>🤖</span>
          <div>
            <h1 style={styles.headerTitle}>AI Support</h1>
            <p style={styles.headerSub}>Admin Dashboard</p>
          </div>
        </div>
        <div style={styles.headerRight}>
          <Link to="/chat" style={styles.navLink}>💬 Chat</Link>
          <Link to="/tickets" style={styles.navLink}>🎫 Tickets</Link>
          <span style={styles.userName}>👤 {user?.full_name || 'Admin'}</span>
          <button onClick={handleLogout} style={styles.logoutBtn}>Logout</button>
        </div>
      </div>

      <div style={styles.content}>
        <div style={styles.pageHeader}>
          <h2 style={styles.pageTitle}>Dashboard Overview</h2>
          <p style={styles.pageSubtitle}>Monitor and manage all support activities</p>
        </div>

        {/* Stat Cards */}
        <div style={styles.statsGrid}>
          {statCards.map((stat) => (
            <div key={stat.label} style={styles.statCard}>
              <div style={styles.statIcon}>{stat.icon}</div>
              <div style={styles.statValue}>{stat.value}</div>
              <div style={styles.statLabel}>{stat.label}</div>
              <div style={{ ...styles.statBar, background: stat.color }} />
            </div>
          ))}
        </div>

        {/* Charts Row */}
        <div style={styles.chartsRow}>
          {/* Ticket Status Pie Chart */}
          <div style={styles.chartCard}>
            <h3 style={styles.chartTitle}>Ticket Status</h3>
            {tickets.length === 0 ? (
              <div style={styles.noData}>No tickets yet</div>
            ) : (
              <ResponsiveContainer width="100%" height={250}>
                <PieChart>
                  <Pie
                    data={statusData}
                    cx="50%"
                    cy="50%"
                    outerRadius={80}
                    dataKey="value"
                    label={({ name, value }) => `${name}: ${value}`}
                  >
                    {statusData.map((entry, index) => (
                      <Cell key={index} fill={entry.color} />
                    ))}
                  </Pie>
                  <Tooltip />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            )}
          </div>

          {/* Priority Bar Chart */}
          <div style={styles.chartCard}>
            <h3 style={styles.chartTitle}>Tickets by Priority</h3>
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={priorityData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="tickets" fill="#667eea" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Agent Performance Chart */}
        <div style={styles.chartCardFull}>
          <h3 style={styles.chartTitle}>Agent Performance</h3>
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={agentData} layout="vertical">
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis type="number" />
              <YAxis dataKey="name" type="category" />
              <Tooltip />
              <Bar dataKey="handled" radius={[0, 4, 4, 0]}>
                {agentData.map((entry, index) => (
                  <Cell key={index} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>

        {/* Agent Status Grid */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>Agent Status</h3>
          <div style={styles.agentGrid}>
            {[
              { name: 'FAQ Agent', icon: '📚', color: '#8b5cf6', desc: 'Answers policy questions', handled: 45 },
              { name: 'Order Agent', icon: '📦', color: '#3b82f6', desc: 'Tracks order status', handled: 30 },
              { name: 'Refund Agent', icon: '💰', color: '#ef4444', desc: 'Processes refunds', handled: 15 },
              { name: 'Ticket Agent', icon: '🎫', color: '#f59e0b', desc: 'Creates support tickets', handled: 10 },
            ].map((agent) => (
              <div key={agent.name} style={styles.agentCard}>
                <div style={{ ...styles.agentIcon, background: agent.color }}>
                  {agent.icon}
                </div>
                <div style={styles.agentName}>{agent.name}</div>
                <div style={styles.agentDesc}>{agent.desc}</div>
                <div style={styles.agentHandled}>{agent.handled} requests handled</div>
                <div style={{ ...styles.agentStatus, background: '#dcfce7', color: '#166534' }}>
                  ● Active
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Recent Tickets */}
        <div style={styles.section}>
          <h3 style={styles.sectionTitle}>Recent Tickets</h3>
          {loading && <p style={styles.loadingText}>Loading...</p>}
          {!loading && tickets.length === 0 && (
            <div style={styles.emptyTickets}>
              <p>No tickets yet — start a chat to create tickets</p>
            </div>
          )}
          <div style={styles.ticketList}>
            {tickets.slice(0, 10).map((ticket) => (
              <div key={ticket.id} style={styles.ticketRow}>
                <div style={styles.ticketLeft}>
                  <span style={styles.ticketNumber}>#{ticket.ticket_number}</span>
                  <span style={styles.ticketTitle}>{ticket.title}</span>
                </div>
                <div style={styles.ticketRight}>
                  <span style={{
                    ...styles.badge,
                    background: ticket.priority === 'urgent' ? '#ef4444' :
                                ticket.priority === 'high' ? '#f59e0b' :
                                ticket.priority === 'medium' ? '#3b82f6' : '#10b981'
                  }}>
                    {ticket.priority}
                  </span>
                  <span style={{
                    ...styles.badge,
                    background: ticket.status === 'open' ? '#3b82f6' :
                                ticket.status === 'resolved' ? '#10b981' : '#f59e0b'
                  }}>
                    {ticket.status}
                  </span>
                  <span style={styles.ticketDate}>
                    {new Date(ticket.created_at).toLocaleDateString()}
                  </span>
                </div>
              </div>
            ))}
          </div>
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
  content: { padding: '32px 24px', maxWidth: '1200px', margin: '0 auto', width: '100%' },
  pageHeader: { marginBottom: '24px' },
  pageTitle: { fontSize: '24px', fontWeight: '700', color: '#1a1a1a' },
  pageSubtitle: { color: '#666', marginTop: '4px' },
  statsGrid: {
    display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '16px', marginBottom: '24px'
  },
  statCard: {
    background: 'white', borderRadius: '12px', padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)', position: 'relative', overflow: 'hidden'
  },
  statIcon: { fontSize: '32px', marginBottom: '12px' },
  statValue: { fontSize: '36px', fontWeight: '700', color: '#1a1a1a', marginBottom: '4px' },
  statLabel: { fontSize: '14px', color: '#666' },
  statBar: { position: 'absolute', bottom: 0, left: 0, right: 0, height: '4px' },
  chartsRow: {
    display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))',
    gap: '16px', marginBottom: '24px'
  },
  chartCard: {
    background: 'white', borderRadius: '12px', padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  },
  chartCardFull: {
    background: 'white', borderRadius: '12px', padding: '24px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)', marginBottom: '24px'
  },
  chartTitle: { fontSize: '16px', fontWeight: '600', color: '#1a1a1a', marginBottom: '16px' },
  noData: { textAlign: 'center', color: '#666', padding: '40px' },
  section: { marginBottom: '24px' },
  sectionTitle: { fontSize: '18px', fontWeight: '600', color: '#1a1a1a', marginBottom: '16px' },
  agentGrid: {
    display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(200px, 1fr))',
    gap: '16px'
  },
  agentCard: {
    background: 'white', borderRadius: '12px', padding: '20px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)', textAlign: 'center'
  },
  agentIcon: {
    width: '48px', height: '48px', borderRadius: '12px',
    display: 'flex', alignItems: 'center', justifyContent: 'center',
    fontSize: '24px', margin: '0 auto 12px'
  },
  agentName: { fontSize: '14px', fontWeight: '600', color: '#1a1a1a', marginBottom: '4px' },
  agentDesc: { fontSize: '12px', color: '#666', marginBottom: '8px' },
  agentHandled: { fontSize: '13px', fontWeight: '500', color: '#667eea', marginBottom: '8px' },
  agentStatus: {
    display: 'inline-block', padding: '3px 10px',
    borderRadius: '10px', fontSize: '11px', fontWeight: '500'
  },
  ticketList: {
    background: 'white', borderRadius: '12px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)', overflow: 'hidden'
  },
  ticketRow: {
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    padding: '16px 20px', borderBottom: '1px solid #f3f4f6'
  },
  ticketLeft: { display: 'flex', alignItems: 'center', gap: '12px', flex: 1 },
  ticketRight: { display: 'flex', alignItems: 'center', gap: '8px' },
  ticketNumber: { fontSize: '12px', color: '#666', fontWeight: '500', whiteSpace: 'nowrap' },
  ticketTitle: { fontSize: '14px', color: '#1a1a1a', fontWeight: '500' },
  badge: {
    padding: '3px 10px', borderRadius: '10px',
    fontSize: '11px', color: 'white', fontWeight: '500'
  },
  ticketDate: { fontSize: '12px', color: '#999', whiteSpace: 'nowrap' },
  loadingText: { color: '#666', textAlign: 'center', padding: '20px' },
  emptyTickets: {
    background: 'white', borderRadius: '12px', padding: '40px',
    textAlign: 'center', color: '#666', boxShadow: '0 2px 8px rgba(0,0,0,0.06)'
  }
}