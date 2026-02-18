export default function OrderSummary({ order, onClose }) {
  if (!order) return null

  const orderTypeColors = {
    delivery: { bg: '#1a2e1a', border: '#2d5a2d', text: '#4ade80', label: 'Delivery' },
    pickup: { bg: '#1a1a2e', border: '#2d2d5a', text: '#818cf8', label: 'Pickup' },
    reservation: { bg: '#2e1a1a', border: '#5a2d2d', text: '#f87171', label: 'Reservation' }
  }

  const typeStyle = orderTypeColors[order.order_type] || orderTypeColors.pickup

  function formatDate(iso) {
    if (!iso) return 'N/A'
    try {
      return new Date(iso).toLocaleString('en-US', {
        weekday: 'short', year: 'numeric', month: 'short', day: 'numeric',
        hour: '2-digit', minute: '2-digit'
      })
    } catch {
      return iso
    }
  }

  return (
    <div style={{
      height: '100%',
      display: 'flex',
      flexDirection: 'column',
      background: '#0a0a0a',
      overflow: 'hidden',
      animation: 'slideIn 0.4s ease'
    }}>
      {/* Header */}
      <div style={{
        padding: '20px 24px',
        background: 'linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)',
        borderBottom: '1px solid #1e1e3a',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'space-between',
        flexShrink: 0
      }}>
        <div>
          <h2 style={{ fontSize: '18px', fontWeight: 700, color: '#fff' }}>
            Order Confirmed
          </h2>
          <p style={{ fontSize: '13px', color: '#8b8fa3', marginTop: '4px' }}>
            {order.order_id}
          </p>
        </div>
        <button
          onClick={onClose}
          style={{
            width: 32, height: 32, borderRadius: '8px',
            background: 'rgba(255,255,255,0.05)', border: '1px solid #333',
            color: '#888', fontSize: '18px', cursor: 'pointer',
            display: 'flex', alignItems: 'center', justifyContent: 'center'
          }}
        >
          x
        </button>
      </div>

      {/* Content */}
      <div style={{ flex: 1, overflowY: 'auto', padding: '24px' }}>

        {/* Status Badge */}
        <div style={{
          display: 'inline-flex', alignItems: 'center', gap: '8px',
          padding: '6px 14px', borderRadius: '20px',
          background: '#0a2e0a', border: '1px solid #1a5a1a',
          marginBottom: '24px'
        }}>
          <div style={{
            width: 8, height: 8, borderRadius: '50%',
            background: '#22c55e', boxShadow: '0 0 6px rgba(34,197,94,0.5)'
          }} />
          <span style={{ fontSize: '13px', color: '#4ade80', fontWeight: 500 }}>
            {order.status?.toUpperCase() || 'CONFIRMED'}
          </span>
        </div>

        {/* Customer Info Card */}
        <div style={cardStyle}>
          <h3 style={cardTitleStyle}>Customer</h3>
          <div style={{ display: 'grid', gap: '12px' }}>
            <InfoRow label="Name" value={order.customer_name} />
            <InfoRow label="Phone" value={order.phone_number} />
            <InfoRow label="Order Type" value={
              <span style={{
                padding: '3px 10px', borderRadius: '6px',
                background: typeStyle.bg, border: `1px solid ${typeStyle.border}`,
                color: typeStyle.text, fontSize: '12px', fontWeight: 600
              }}>
                {typeStyle.label}
              </span>
            } />
          </div>
        </div>

        {/* Items Card */}
        <div style={cardStyle}>
          <h3 style={cardTitleStyle}>Order Items</h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
            {order.items?.map((item, i) => (
              <div key={i} style={{
                display: 'flex', justifyContent: 'space-between', alignItems: 'center',
                padding: '10px 14px', background: '#111', borderRadius: '10px',
                border: '1px solid #1e1e1e'
              }}>
                <div>
                  <div style={{ fontSize: '14px', fontWeight: 500, color: '#e5e5e5', textTransform: 'capitalize' }}>
                    {item.item}
                  </div>
                  <div style={{ fontSize: '12px', color: '#888', marginTop: '2px' }}>
                    {item.size} x {item.quantity}
                  </div>
                </div>
                <div style={{ fontSize: '14px', fontWeight: 600, color: '#e94560' }}>
                  ${(item.unit_price ? (item.unit_price * item.quantity) : item.line_total || 0).toFixed(2)}
                </div>
              </div>
            ))}
          </div>

          {/* Total */}
          <div style={{
            display: 'flex', justifyContent: 'space-between', alignItems: 'center',
            padding: '14px 16px', marginTop: '12px',
            background: 'linear-gradient(135deg, rgba(233,69,96,0.1), rgba(194,49,82,0.05))',
            borderRadius: '10px', border: '1px solid rgba(233,69,96,0.2)'
          }}>
            <span style={{ fontSize: '15px', fontWeight: 600, color: '#ccc' }}>Total</span>
            <span style={{ fontSize: '20px', fontWeight: 700, color: '#e94560' }}>
              ${order.total_price?.toFixed(2) || '0.00'}
            </span>
          </div>
        </div>

        {/* Details Card */}
        <div style={cardStyle}>
          <h3 style={cardTitleStyle}>Details</h3>
          <div style={{ display: 'grid', gap: '12px' }}>
            {order.scheduled_time && (
              <InfoRow label="Scheduled Time" value={formatDate(order.scheduled_time)} />
            )}
            {order.delivery_address && (
              <InfoRow label="Delivery Address" value={order.delivery_address} />
            )}
            {order.number_of_guests && (
              <InfoRow label="Guests" value={order.number_of_guests} />
            )}
            {order.reservation_duration && (
              <InfoRow label="Duration" value={order.reservation_duration} />
            )}
            {order.special_requests && (
              <InfoRow label="Special Requests" value={order.special_requests} />
            )}
            <InfoRow label="Order Date" value={formatDate(order.created_at)} />
          </div>
        </div>
      </div>

      <style>{`
        @keyframes slideIn {
          from { opacity: 0; transform: translateX(30px); }
          to { opacity: 1; transform: translateX(0); }
        }
      `}</style>
    </div>
  )
}

function InfoRow({ label, value }) {
  return (
    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
      <span style={{ fontSize: '13px', color: '#888' }}>{label}</span>
      <span style={{ fontSize: '13px', color: '#e5e5e5', fontWeight: 500, textAlign: 'right' }}>
        {value || 'N/A'}
      </span>
    </div>
  )
}

const cardStyle = {
  background: '#141420',
  borderRadius: '14px',
  border: '1px solid #1e1e3a',
  padding: '20px',
  marginBottom: '16px'
}

const cardTitleStyle = {
  fontSize: '13px',
  fontWeight: 600,
  color: '#8b8fa3',
  textTransform: 'uppercase',
  letterSpacing: '0.5px',
  marginBottom: '16px'
}
