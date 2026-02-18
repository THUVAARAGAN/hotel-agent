import { useState, useEffect } from 'react'
import Header from './components/Header'
import ChatWindow from './components/ChatWindow'
import ChatInput from './components/ChatInput'
import OrderSummary from './components/OrderSummary'

const API = '/api'

export default function App() {
  const [messages, setMessages] = useState([])
  const [sessionId, setSessionId] = useState(null)
  const [loading, setLoading] = useState(false)
  const [confirmedOrder, setConfirmedOrder] = useState(null)
  const [showOrder, setShowOrder] = useState(false)

  useEffect(() => {
    startChat()
  }, [])

  async function startChat() {
    setLoading(true)
    try {
      const res = await fetch(`${API}/start`, { method: 'POST' })
      const data = await res.json()
      setSessionId(data.session_id)
      setMessages([{ role: 'assistant', content: data.reply }])
    } catch (err) {
      setMessages([{ role: 'assistant', content: 'Failed to connect to server. Please make sure the backend is running.' }])
    }
    setLoading(false)
  }

  async function sendMessage(text) {
    if (!text.trim() || loading) return

    const userMsg = { role: 'user', content: text }
    setMessages(prev => [...prev, userMsg])
    setLoading(true)

    try {
      const res = await fetch(`${API}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: text, session_id: sessionId })
      })
      const data = await res.json()

      setMessages(prev => [...prev, { role: 'assistant', content: data.reply }])
      setSessionId(data.session_id)

      if (data.confirmed_order) {
        setConfirmedOrder(data.confirmed_order)
        setShowOrder(true)
      }
    } catch (err) {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Connection error. Please try again.' }])
    }
    setLoading(false)
  }

  function handleNewChat() {
    setMessages([])
    setSessionId(null)
    setConfirmedOrder(null)
    setShowOrder(false)
    startChat()
  }

  return (
    <div style={{ display: 'flex', height: '100vh', overflow: 'hidden' }}>
      {/* Main Chat Panel */}
      <div style={{
        flex: showOrder ? '0 0 55%' : '1',
        display: 'flex',
        flexDirection: 'column',
        transition: 'flex 0.3s ease',
        borderRight: showOrder ? '1px solid #1e1e1e' : 'none'
      }}>
        <Header onNewChat={handleNewChat} />
        <ChatWindow messages={messages} loading={loading} />
        <ChatInput onSend={sendMessage} disabled={loading} />
      </div>

      {/* Order Summary Panel */}
      {showOrder && confirmedOrder && (
        <div style={{
          flex: '0 0 45%',
          display: 'flex',
          flexDirection: 'column',
          overflow: 'hidden',
          animation: 'slideIn 0.3s ease'
        }}>
          <OrderSummary order={confirmedOrder} onClose={() => setShowOrder(false)} />
        </div>
      )}
    </div>
  )
}
