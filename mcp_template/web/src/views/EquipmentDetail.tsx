import type { EquipmentClassDetail } from '../types'
import { makePlaceholder } from '../utils/placeholder'
import { useNavigation } from '../context/NavigationContext'
import AskGptButton from '../components/AskGptButton'

function detailMessage(data: EquipmentClassDetail): string {
  const path = data.category_name_hierarchy.join(' › ')
  return (
    `I'm viewing the ${data.name} (${path}). ` +
    `Can you help me decide if this is the right equipment for my job, ` +
    `suggest comparable alternatives, or answer questions about it?`
  )
}

export default function EquipmentDetail({ data }: { data: EquipmentClassDetail }) {
  const { back } = useNavigation()

  if (!data.name) {
    return (
      <div className="page">
        <button className="back-btn" onClick={back}>← Back</button>
        <div className="empty-state">{data.description || 'Item not found.'}</div>
      </div>
    )
  }

  const breadcrumb = data.category_name_hierarchy.join(' › ')

  return (
    <div className="page">
      <button className="back-btn" onClick={back}>← Back</button>

      <div className="detail-hero">
        <img
          src={data.image_url}
          alt={data.name}
          onError={e => {
            ;(e.target as HTMLImageElement).src = makePlaceholder(
              data.category_name_hierarchy[0] ?? data.category_name,
              String(data.equipment_class_id),
            )
          }}
        />
        <div className="detail-hero-overlay" />
        <div className="detail-hero-meta">
          <div className="detail-hero-title">{data.name}</div>
          <div className="detail-hero-sub">{breadcrumb}</div>
        </div>
      </div>

      <div className="detail-meta-row">
        <span className="detail-slug">{data.slug}</span>
        <span className="detail-contact-pill">Contact for pricing</span>
      </div>

      {data.description && (
        <div className="detail-card">
          <div className="section-heading">About this equipment</div>
          <p className="detail-desc">{data.description}</p>
        </div>
      )}

      <div className="detail-card detail-cta-card">
        <div className="detail-cta-heading">Ready to rent?</div>
        <p className="detail-cta-body">
          Contact an EquipmentShare representative to check availability, get a quote, and arrange delivery.
        </p>
        <a
          href={`https://www.equipmentshare.com/rent/equipment-classes/${data.slug}`}
          target="_blank"
          rel="noopener noreferrer"
          className="detail-cta-link"
        >
          View on EquipmentShare.com →
        </a>
      </div>

      <AskGptButton
        message={detailMessage(data)}
        label="💬 Ask GPT about this equipment"
      />
    </div>
  )
}
