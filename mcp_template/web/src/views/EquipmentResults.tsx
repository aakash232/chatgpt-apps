import { useState } from 'react'
import type { SearchEquipmentResult, EquipmentSummary } from '../types'
import { makePlaceholder } from '../utils/placeholder'
import { useNavigation } from '../context/NavigationContext'
import AskGptButton from '../components/AskGptButton'

export default function EquipmentResults({ data }: { data: SearchEquipmentResult }) {
  const { navigate, canGoBack, back } = useNavigation()
  const [loading, setLoading] = useState<string | null>(null)

  const handleCard = async (sku: string) => {
    if (loading) return
    setLoading(sku)
    await navigate('get_equipment_details', { sku })
    setLoading(null)
  }

  const items = data.items ?? []

  return (
    <div className="page">
      {canGoBack && (
        <button className="back-btn" onClick={back}>← Back</button>
      )}

      <div className="page-header">
        <div className="page-header-left">
          <div className="page-title">
            {data.query ? `Results for "${data.query}"` : 'Equipment'}
          </div>
          <div className="page-subtitle">
            {items.length > 0
              ? `${items.length} item${items.length === 1 ? '' : 's'} available`
              : data.message || 'No items found'}
          </div>
        </div>
      </div>

      {items.length === 0 ? (
        <div className="empty-state">{data.message || 'No equipment found.'}</div>
      ) : (
        <>
          <div className="eq-grid">
            {items.map(item => (
              <EquipmentCard
                key={item.sku}
                item={item}
                isBusy={loading === item.sku}
                onClick={() => handleCard(item.sku)}
              />
            ))}
          </div>
          <AskGptButton
            message={
              `I'm browsing ${items.length} result${items.length === 1 ? '' : 's'}` +
              (data.query ? ` for "${data.query}"` : '') +
              `. The options are: ${items.map(i => `${i.name} ($${i.daily_rate}/day)`).join(', ')}. ` +
              `Can you help me compare these, recommend the best fit for a typical job, or suggest what to look for?`
            }
            label="💬 Ask GPT to help compare"
          />
        </>
      )}
    </div>
  )
}

function EquipmentCard({ item, isBusy, onClick }: {
  item: EquipmentSummary
  isBusy: boolean
  onClick: () => void
}) {
  return (
    <div className={`eq-card${isBusy ? ' eq-busy' : ''}`} onClick={onClick}>
      <div className="eq-img-wrap">
        <img
          src={item.image_url}
          alt={item.name}
          loading="lazy"
          onError={e => { (e.target as HTMLImageElement).src = makePlaceholder(item.category, item.sku) }}
        />
        <div className="eq-img-overlay" />
        <span className="eq-tag">{item.tag || 'CORE SOLUTIONS'}</span>
      </div>

      <div className="eq-body">
        <div className="eq-name">{item.name}</div>
        <div className="eq-sub">
          {item.brand} · {item.model}
          {item.platform_height_ft != null && <> · {item.platform_height_ft} ft platform</>}
        </div>
        <div className="eq-price-row">
          <span className="eq-price">${item.daily_rate}</span>
          <span className="eq-price-unit">/ day</span>
        </div>
        {isBusy && <div className="eq-loading-label">Loading details…</div>}
      </div>
    </div>
  )
}
