import { useState } from 'react'

export default function ChatInput({ onSend, disabled }) {
  const [text, setText] = useState('')

  function handleSubmit(e) {
    e.preventDefault()
    if (!text.trim() || disabled) return
    onSend(text)
    setText('')
  }

  return (
    <form onSubmit={handleSubmit} style={{
      padding: '16px 24px',
      background: '#0f0f0f',
      borderTop: '1px solid #1e1e1e',
      flexShrink: 0
    }}>
      <div style={{
        display: 'flex',
        gap: '12px',
        alignItems: 'center',
        background: '#1a1a2e',
        borderRadius: '14px',
        padding: '6px 6px 6px 18px',
        border: '1px solid #252540',
        transition: 'border-color 0.2s'
      }}>
        <input
          type="text"
          value={text}
          onChange={e => setText(e.target.value)}
          placeholder={disabled ? 'Waiting for response...' : 'Type your message...'}
          disabled={disabled}
          autoFocus
          style={{
            flex: 1,
            background: 'transparent',
            border: 'none',
            outline: 'none',
            color: '#e5e5e5',
            fontSize: '14px',
            fontFamily: 'inherit'
          }}
        />
        <button
          type="submit"
          disabled={disabled || !text.trim()}
          style={{
            padding: '10px 20px',
            background: disabled || !text.trim()
              ? '#333'
              : 'linear-gradient(135deg, #e94560, #c23152)',
            border: 'none',
            borderRadius: '10px',
            color: '#fff',
            fontSize: '14px',
            fontWeight: 600,
            cursor: disabled || !text.trim() ? 'not-allowed' : 'pointer',
            transition: 'all 0.2s',
            opacity: disabled || !text.trim() ? 0.5 : 1
          }}
        >
          Send
        </button>
      </div>
    </form>
  )
}
