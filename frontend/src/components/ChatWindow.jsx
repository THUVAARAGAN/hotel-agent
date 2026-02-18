import { useEffect, useRef } from 'react'
import MessageBubble from './MessageBubble'

export default function ChatWindow({ messages, loading }) {
  const bottomRef = useRef(null)

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  return (
    <div style={{
      flex: 1,
      overflowY: 'auto',
      padding: '24px',
      display: 'flex',
      flexDirection: 'column',
      gap: '16px',
      background: '#0f0f0f'
    }}>
      {messages.map((msg, i) => (
        <MessageBubble key={i} message={msg} />
      ))}

      {loading && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          gap: '12px',
          padding: '16px 20px',
          maxWidth: '120px'
        }}>
          <div style={{ display: 'flex', gap: '4px' }}>
            <span className="dot dot1" />
            <span className="dot dot2" />
            <span className="dot dot3" />
          </div>
          <style>{`
            .dot {
              width: 8px;
              height: 8px;
              border-radius: 50%;
              background: #e94560;
              animation: bounce 1.4s ease-in-out infinite;
            }
            .dot1 { animation-delay: 0s; }
            .dot2 { animation-delay: 0.2s; }
            .dot3 { animation-delay: 0.4s; }
            @keyframes bounce {
              0%, 80%, 100% { transform: scale(0.6); opacity: 0.4; }
              40% { transform: scale(1); opacity: 1; }
            }
          `}</style>
        </div>
      )}

      <div ref={bottomRef} />
    </div>
  )
}
