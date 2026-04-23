import type { EquipmentDetailsResult } from '../types'
import { makePlaceholder } from '../utils/placeholder'
import { useNavigation } from '../context/NavigationContext'
import AskGptButton from '../components/AskGptButton'

function detailMessage(data: EquipmentDetailsResult): string {
  return (
    `I'm viewing the ${data.name} (SKU: ${data.sku}) — ${data.brand} ${data.model}, ` +
    `${data.category} / ${data.subcategory}. ` +
    `Rates: $${data.daily_rate}/day, $${data.weekly_rate}/week, $${data.monthly_rate}/4-week. ` +
    `Can you help me decide if this is the right equipment for my job, ` +
    `suggest comparable alternatives, or answer any questions about it?`
  )
}

export default function EquipmentDetail({ data }: { data: EquipmentDetailsResult }) {
  const { back } = useNavigation()

  if (!data.name) {
    return (
      <div className="page">
        <button className="back-btn" onClick={back}>← Back</button>
        <div className="empty-state">{data.short_description || 'Item not found.'}</div>
      </div>
    )
  }

  return (
    <div className="page">
      <button className="back-btn" onClick={back}>← Back</button>

      <div className="detail-hero">
        <img
          src={data.image_url}
          alt={data.name}
          onError={e => { (e.target as HTMLImageElement).src = makePlaceholder(data.category, data.sku) }}
        />
        <div className="detail-hero-overlay" />
        <span className="detail-hero-badge">{data.tag || 'CORE SOLUTIONS'}</span>
        <div className="detail-hero-meta">
          <div className="detail-hero-title">{data.name}</div>
          <div className="detail-hero-sub">
            {data.category} · {data.subcategory} · {data.brand} {data.model}
          </div>
        </div>
      </div>

      <span className="detail-sku">SKU: {data.sku}</span>

      <div className="rates-row">
        <div className="rate-box">
          <div className="rate-label">Daily</div>
          <div className="rate-num">${data.daily_rate}<span className="rate-unit">USD</span></div>
        </div>
        <div className="rate-box">
          <div className="rate-label">Weekly</div>
          <div className="rate-num">${data.weekly_rate}<span className="rate-unit">USD</span></div>
        </div>
        <div className="rate-box">
          <div className="rate-label">4-Week</div>
          <div className="rate-num">${data.monthly_rate}<span className="rate-unit">USD</span></div>
        </div>
      </div>

      <div className="detail-card">
        <div className="section-heading">Description</div>
        <p className="detail-desc">{data.short_description}</p>
      </div>

      {data.specs.length > 0 && (
        <div className="detail-card">
          <div className="section-heading">Specifications</div>
          <table className="specs-table">
            <tbody>
              {data.specs.map(s => (
                <tr key={s.key}>
                  <th>{s.key}</th>
                  <td>{s.value}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {data.key_features.length > 0 && (
        <div className="detail-card">
          <div className="section-heading">Key Features</div>
          <ul className="features-list">
            {data.key_features.map((f, i) => (
              <li key={i} className="feature-item">
                <span className="feature-check">✓</span>
                {f}
              </li>
            ))}
          </ul>
        </div>
      )}

      <AskGptButton
        message={detailMessage(data)}
        label="💬 Ask GPT about this equipment"
      />
    </div>
  )
}
