export default function Header({ onNewChat }) {
  return (
    <header style={{
      padding: '16px 24px',
      background: 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
      borderBottom: '1px solid #1e1e3a',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'space-between',
      flexShrink: 0
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: '12px' }}>
        <div style={{
          width: 42,
          height: 42,
          borderRadius: '12px',
          background: 'linear-gradient(135deg, #e94560 0%, #c23152 100%)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'center',
          fontSize: '20px',
          fontWeight: 700,
          color: '#fff',
          boxShadow: '0 4px 15px rgba(233, 69, 96, 0.3)'
        }}>
          H
        </div>
        <div>
          <h1 style={{
            fontSize: '18px',
            fontWeight: 700,
            color: '#fff',
            letterSpacing: '-0.3px'
          }}>
            Hottle Restaurant
          </h1>
          <p style={{
            fontSize: '12px',
            color: '#8b8fa3',
            marginTop: '2px'
          }}>
            Order Assistant
          </p>
        </div>
      </div>

      <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
        <div style={{
          width: 8,
          height: 8,
          borderRadius: '50%',
          background: '#22c55e',
          boxShadow: '0 0 8px rgba(34, 197, 94, 0.5)'
        }} />
        <span style={{ fontSize: '12px', color: '#8b8fa3' }}>Online</span>

        <button
          onClick={onNewChat}
          style={{
            marginLeft: '16px',
            padding: '8px 16px',
            background: 'rgba(233, 69, 96, 0.15)',
            border: '1px solid rgba(233, 69, 96, 0.3)',
            borderRadius: '8px',
            color: '#e94560',
            fontSize: '13px',
            fontWeight: 500,
            cursor: 'pointer',
            transition: 'all 0.2s'
          }}
          onMouseEnter={e => {
            e.target.style.background = 'rgba(233, 69, 96, 0.25)'
          }}
          onMouseLeave={e => {
            e.target.style.background = 'rgba(233, 69, 96, 0.15)'
          }}
        >
          New Chat
        </button>
      </div>
    </header>
  )
}
