export default function MessageBubble({ message }) {
  const isUser = message.role === 'user'

  return (
    <div style={{
      display: 'flex',
      justifyContent: isUser ? 'flex-end' : 'flex-start',
      animation: 'fadeIn 0.3s ease'
    }}>
      <div style={{
        display: 'flex',
        gap: '10px',
        maxWidth: '75%',
        flexDirection: isUser ? 'row-reverse' : 'row',
        alignItems: 'flex-start'
      }}>
        {/* Avatar */}
        <div style={{
          width: 32,
          height: 32,
          borderRadius: '50%',
          background: isUser
            ? 'linear-gradient(135deg, #3b82f6, #1d4ed8)'
            : 'linear-gradient(135deg, #e94560, #c23152)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: '13px',
          fontWeight: 700,
          color: '#fff',
          flexShrink: 0
        }}>
          {isUser ? 'U' : 'H'}
        </div>

        {/* Message bubble */}
        <div style={{
          padding: '12px 16px',
          borderRadius: isUser ? '16px 16px 4px 16px' : '16px 16px 16px 4px',
          background: isUser
            ? 'linear-gradient(135deg, #3b82f6, #2563eb)'
            : '#1a1a2e',
          color: '#f0f0f0',
          fontSize: '14px',
          lineHeight: '1.6',
          boxShadow: isUser
            ? '0 2px 10px rgba(59, 130, 246, 0.2)'
            : '0 2px 10px rgba(0, 0, 0, 0.3)',
          border: isUser ? 'none' : '1px solid #252540',
          whiteSpace: 'pre-wrap',
          wordBreak: 'break-word'
        }}>
          {message.content}
        </div>
      </div>

      <style>{`
        @keyframes fadeIn {
          from { opacity: 0; transform: translateY(8px); }
          to { opacity: 1; transform: translateY(0); }
        }
      `}</style>
    </div>
  )
}
