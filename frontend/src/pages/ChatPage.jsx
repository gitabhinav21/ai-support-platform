import { useState, useEffect, useRef } from 'react'
import { useNavigate, Link } from 'react-router-dom'
import ReactMarkdown from 'react-markdown'
import { chatAPI } from '../api/index.js'
import api from '../api/index.js'
import useStore from '../store/useStore.js'

export default function ChatPage() {
  const navigate = useNavigate()
  const messagesEndRef = useRef(null)
  const wsRef = useRef(null)
  const [input, setInput] = useState('')
  const [streamingMessage, setStreamingMessage] = useState('')
  const [isStreaming, setIsStreaming] = useState(false)

  const {
    messages, conversationId, isLoading,
    isAuthenticated, user, logout,
    addMessage, setConversationId, setLoading, clearMessages
  } = useStore()

  useEffect(() => {
    if (!isAuthenticated) navigate('/login')
  }, [isAuthenticated, navigate])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingMessage])

  useEffect(() => {
    if (!conversationId) return
    const ws = new WebSocket(`ws://127.0.0.1:8000/chat/ws/${conversationId}`)
    wsRef.current = ws

    ws.onmessage = (event) => {
      const data = JSON.parse(event.data)
      if (data.type === 'typing') {
        setIsStreaming(true)
        setStreamingMessage('')
      } else if (data.type === 'chunk') {
        setStreamingMessage(prev => prev + data.content)
      } else if (data.type === 'done') {
        setIsStreaming(false)
        addMessage({
          role: 'assistant',
          content: data.content,
          agent: data.agent,
          intent: data.intent,
          sentiment: data.sentiment,
          sentiment_emoji: data.sentiment_emoji,
          should_escalate: data.should_escalate
        })
        setStreamingMessage('')
        setLoading(false)
      } else if (data.type === 'error') {
        setIsStreaming(false)
        addMessage({ role: 'assistant', content: 'Sorry, something went wrong.', agent: 'error' })
        setLoading(false)
      }
    }

    ws.onclose = () => { wsRef.current = null }
    return () => { ws.close() }
  }, [conversationId])

  const initConversation = async (content) => {
    try {
      const response = await chatAPI.sendMessage({ content })
      const newConversationId = response.data.conversation_id
      setConversationId(newConversationId)
      addMessage({
        role: 'assistant',
        content: response.data.response,
        agent: response.data.agent,
        intent: response.data.intent,
        sentiment: response.data.sentiment,
        sentiment_emoji: response.data.sentiment_emoji,
        should_escalate: response.data.should_escalate,
        message_id: response.data.message_id
      })
      setLoading(false)
    } catch (err) {
      addMessage({ role: 'assistant', content: 'Sorry, something went wrong.', agent: 'error' })
      setLoading(false)
    }
  }

  const sendMessage = async () => {
    if (!input.trim() || isLoading || isStreaming) return
    addMessage({ role: 'user', content: input })
    const currentInput = input
    setInput('')
    setLoading(true)

    if (!conversationId) {
      await initConversation(currentInput)
      return
    }

    if (wsRef.current && wsRef.current.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ content: currentInput }))
    } else {
      try {
        const response = await chatAPI.sendMessage({
          content: currentInput,
          conversation_id: conversationId
        })
        addMessage({
          role: 'assistant',
          content: response.data.response,
          agent: response.data.agent,
          intent: response.data.intent,
          sentiment: response.data.sentiment,
          sentiment_emoji: response.data.sentiment_emoji,
          should_escalate: response.data.should_escalate,
          message_id: response.data.message_id
        })
      } catch (err) {
        addMessage({ role: 'assistant', content: 'Sorry, something went wrong.', agent: 'error' })
      } finally {
        setLoading(false)
      }
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      sendMessage()
    }
  }

  const handleLogout = () => { logout(); navigate('/login') }
  const handleNewChat = () => { if (wsRef.current) wsRef.current.close(); clearMessages() }

  const submitFeedback = async (messageId, rating) => {
    try {
      await api.post('/feedback/', { message_id: messageId, rating })
      alert(rating === 5 ? '👍 Thanks for the positive feedback!' : '👎 Thanks! We will improve.')
    } catch (err) {
      console.error('Feedback failed', err)
    }
  }

  const agentColors = {
    faq: '#8b5cf6', order: '#3b82f6', refund: '#ef4444',
    ticket: '#f59e0b', general: '#10b981', error: '#dc2626'
  }

  return (
    <div style={styles.container}>
      <div style={styles.header}>
        <div style={styles.headerLeft}>
          <span style={styles.logo}>🤖</span>
          <div>
            <h1 style={styles.headerTitle}>AI Support</h1>
            <p style={styles.headerSub}>Always here to help</p>
          </div>
        </div>
        <div style={styles.headerRight}>
          <button onClick={handleNewChat} style={styles.newChatBtn}>+ New Chat</button>
          <Link to="/tickets" style={styles.navLink}>🎫 My Tickets</Link>
          {user?.role === 'admin' && (
            <Link to="/admin" style={styles.navLink}>📊 Admin</Link>
          )}
          <span style={styles.userName}>👤 {user?.full_name || 'User'}</span>
          <button onClick={handleLogout} style={styles.logoutBtn}>Logout</button>
        </div>
      </div>

      <div style={styles.messagesContainer}>
        {messages.length === 0 && (
          <div style={styles.emptyState}>
            <p style={styles.emptyIcon}>💬</p>
            <h2 style={styles.emptyTitle}>How can I help you today?</h2>
            <p style={styles.emptySubtitle}>Ask me about orders, refunds, policies, or anything else!</p>
            <div style={styles.suggestions}>
              {['Where is my order?', 'What is your return policy?', 'I want a refund', 'I need help with my account'].map((s) => (
                <button key={s} style={styles.suggestionBtn} onClick={() => setInput(s)}>{s}</button>
              ))}
            </div>
          </div>
        )}

        {messages.map((msg, index) => (
          <div key={index} style={{ ...styles.messageRow, justifyContent: msg.role === 'user' ? 'flex-end' : 'flex-start' }}>
            {msg.role === 'assistant' && <div style={styles.avatar}>🤖</div>}
            <div>
              <div style={{
                ...styles.messageBubble,
                background: msg.role === 'user' ? 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' : 'white',
                color: msg.role === 'user' ? 'white' : '#1a1a1a',
                borderBottomRightRadius: msg.role === 'user' ? '4px' : '16px',
                borderBottomLeftRadius: msg.role === 'user' ? '16px' : '4px',
              }}>
                {msg.role === 'assistant' ? <ReactMarkdown>{msg.content}</ReactMarkdown> : msg.content}
                <div style={styles.tagRow}>
                  {msg.agent && (
                    <div style={{ ...styles.tag, background: agentColors[msg.agent] || '#666' }}>
                      {msg.agent} agent
                    </div>
                  )}
                  {msg.sentiment && msg.sentiment !== 'neutral' && (
                    <div style={{
                      ...styles.tag,
                      background: msg.sentiment === 'positive' ? '#10b981' :
                                  msg.sentiment === 'negative' ? '#ef4444' : '#dc2626'
                    }}>
                      {msg.sentiment_emoji} {msg.sentiment}
                    </div>
                  )}
                  {msg.should_escalate && (
                    <div style={{ ...styles.tag, background: '#dc2626' }}>🚨 escalate</div>
                  )}
                </div>
              </div>

              {msg.role === 'assistant' && msg.message_id && (
                <div style={styles.feedbackRow}>
                  <span style={styles.feedbackLabel}>Was this helpful?</span>
                  <button style={styles.feedbackBtn} onClick={() => submitFeedback(msg.message_id, 5)}>👍</button>
                  <button style={styles.feedbackBtn} onClick={() => submitFeedback(msg.message_id, 1)}>👎</button>
                </div>
              )}
            </div>
            {msg.role === 'user' && <div style={styles.userAvatar}>👤</div>}
          </div>
        ))}

        {isStreaming && (
          <div style={{ ...styles.messageRow, justifyContent: 'flex-start' }}>
            <div style={styles.avatar}>🤖</div>
            <div style={{ ...styles.messageBubble, background: 'white', color: '#1a1a1a' }}>
              {streamingMessage
                ? <ReactMarkdown>{streamingMessage + ' ▋'}</ReactMarkdown>
                : <div style={styles.typing}>
                    <span style={styles.dot}></span>
                    <span style={styles.dot}></span>
                    <span style={styles.dot}></span>
                  </div>
              }
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div style={styles.inputContainer}>
        <div style={styles.inputWrapper}>
          <textarea
            style={styles.textarea}
            placeholder="Type your message... (Enter to send)"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            rows={1}
          />
          <button
            onClick={sendMessage}
            disabled={isLoading || isStreaming || !input.trim()}
            style={{ ...styles.sendBtn, opacity: isLoading || isStreaming || !input.trim() ? 0.5 : 1 }}
          >
            ➤
          </button>
        </div>
        <p style={styles.inputHint}>
          {isStreaming ? '⚡ AI is typing...' : 'Press Enter to send · Shift+Enter for new line'}
        </p>
      </div>
    </div>
  )
}

const styles = {
  container: { display: 'flex', flexDirection: 'column', height: '100vh', background: '#f0f2f5' },
  header: {
    display: 'flex', justifyContent: 'space-between', alignItems: 'center',
    padding: '16px 24px', background: 'white', boxShadow: '0 2px 8px rgba(0,0,0,0.08)', zIndex: 10
  },
  headerLeft: { display: 'flex', alignItems: 'center', gap: '12px' },
  logo: { fontSize: '32px' },
  headerTitle: { fontSize: '20px', fontWeight: '700', color: '#1a1a1a' },
  headerSub: { fontSize: '12px', color: '#666' },
  headerRight: { display: 'flex', alignItems: 'center', gap: '16px' },
  newChatBtn: {
    padding: '8px 16px', background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white', border: 'none', borderRadius: '8px', cursor: 'pointer', fontSize: '14px', fontWeight: '500'
  },
  navLink: { color: '#667eea', textDecoration: 'none', fontWeight: '500', fontSize: '14px' },
  userName: { fontSize: '14px', color: '#444' },
  logoutBtn: {
    padding: '8px 16px', background: 'transparent',
    border: '1px solid #e5e7eb', borderRadius: '8px', cursor: 'pointer', fontSize: '14px', color: '#666'
  },
  messagesContainer: {
    flex: 1, overflowY: 'auto', padding: '24px',
    display: 'flex', flexDirection: 'column', gap: '16px'
  },
  emptyState: { textAlign: 'center', marginTop: '60px' },
  emptyIcon: { fontSize: '48px', marginBottom: '16px' },
  emptyTitle: { fontSize: '24px', fontWeight: '600', color: '#1a1a1a' },
  emptySubtitle: { color: '#666', marginTop: '8px', marginBottom: '32px' },
  suggestions: { display: 'flex', flexWrap: 'wrap', gap: '8px', justifyContent: 'center' },
  suggestionBtn: {
    padding: '10px 18px', background: 'white', border: '1px solid #e5e7eb',
    borderRadius: '20px', cursor: 'pointer', fontSize: '14px', color: '#444'
  },
  messageRow: { display: 'flex', alignItems: 'flex-end', gap: '8px' },
  avatar: {
    width: '36px', height: '36px', borderRadius: '50%', background: 'white',
    display: 'flex', alignItems: 'center', justifyContent: 'center',
    fontSize: '20px', flexShrink: 0, boxShadow: '0 2px 8px rgba(0,0,0,0.1)'
  },
  userAvatar: {
    width: '36px', height: '36px', borderRadius: '50%', background: '#667eea',
    display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '18px', flexShrink: 0
  },
  messageBubble: {
    maxWidth: '70%', padding: '14px 18px', borderRadius: '16px',
    boxShadow: '0 2px 8px rgba(0,0,0,0.06)', fontSize: '15px', lineHeight: '1.6'
  },
  tagRow: { display: 'flex', gap: '6px', flexWrap: 'wrap', marginTop: '8px' },
  tag: {
    display: 'inline-block', padding: '2px 8px', borderRadius: '10px',
    fontSize: '11px', color: 'white', fontWeight: '500'
  },
  feedbackRow: { display: 'flex', alignItems: 'center', gap: '8px', marginTop: '6px', marginLeft: '4px' },
  feedbackLabel: { fontSize: '12px', color: '#999' },
  feedbackBtn: {
    background: 'none', border: '1px solid #e5e7eb',
    borderRadius: '6px', padding: '2px 8px', cursor: 'pointer', fontSize: '14px'
  },
  typing: { display: 'flex', gap: '4px', alignItems: 'center', padding: '4px 0' },
  dot: { width: '8px', height: '8px', borderRadius: '50%', background: '#667eea' },
  inputContainer: { padding: '16px 24px', background: 'white', boxShadow: '0 -2px 8px rgba(0,0,0,0.06)' },
  inputWrapper: {
    display: 'flex', gap: '12px', alignItems: 'flex-end', background: '#f9fafb',
    border: '1px solid #e5e7eb', borderRadius: '12px', padding: '8px 8px 8px 16px'
  },
  textarea: {
    flex: 1, border: 'none', background: 'transparent', outline: 'none',
    fontSize: '15px', resize: 'none', fontFamily: 'inherit', lineHeight: '1.5'
  },
  sendBtn: {
    width: '40px', height: '40px', borderRadius: '8px',
    background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    color: 'white', border: 'none', cursor: 'pointer', fontSize: '18px',
    display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0
  },
  inputHint: { fontSize: '11px', color: '#999', marginTop: '8px', textAlign: 'center' }
}