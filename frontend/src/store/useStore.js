import { create } from 'zustand'

const useStore = create((set) => ({
  // Auth state
  user: JSON.parse(localStorage.getItem('user') || 'null'),
  token: localStorage.getItem('token') || null,
  isAuthenticated: !!localStorage.getItem('token'),

  // Chat state
  messages: [],
  conversationId: null,
  isLoading: false,

  // Auth actions
  login: (token, user) => {
    localStorage.setItem('token', token)
    localStorage.setItem('user', JSON.stringify(user))
    set({ token, user, isAuthenticated: true })
  },

  logout: () => {
    localStorage.removeItem('token')
    localStorage.removeItem('user')
    set({
      token: null,
      user: null,
      isAuthenticated: false,
      messages: [],
      conversationId: null
    })
  },

  // Chat actions
  addMessage: (message) => set((state) => ({
    messages: [...state.messages, message]
  })),

  setConversationId: (id) => set({ conversationId: id }),
  setLoading: (isLoading) => set({ isLoading }),
  clearMessages: () => set({ messages: [], conversationId: null })
}))

export default useStore