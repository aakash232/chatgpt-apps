import { useState } from 'react'
import type { ListCategoriesResult } from '../types'
import { CAT_EMOJI } from '../constants/categoryEmojis'
import { useNavigation } from '../context/NavigationContext'

export default function CategoryBrowser({ data }: { data: ListCategoriesResult }) {
  const { navigate } = useNavigation()
  const [loading, setLoading] = useState<string | null>(null)

  const handleClick = async (id: string, name: string) => {
    if (loading) return
    setLoading(id)
    await navigate('browse_equipment', { category_id: id, category_name: name })
    setLoading(null)
  }

  return (
    <div className="page">
      <div className="page-header">
        <div className="page-header-left">
          <div className="page-title">EquipmentShare</div>
          <div className="page-subtitle">Select a category to browse available equipment</div>
        </div>
      </div>

      <div className="cat-grid">
        {data.categories.map(cat => {
          const isLoading = loading === cat.id
          return (
            <div
              key={cat.id}
              className={`cat-card${isLoading ? ' cat-loading' : ''}`}
              onClick={() => handleClick(cat.id, cat.name)}
            >
              <div className="cat-img-wrap">
                {cat.image_url ? (
                  <img
                    src={cat.image_url}
                    alt={cat.name}
                    loading="lazy"
                    onError={e => {
                      const el = e.target as HTMLImageElement
                      el.style.display = 'none'
                      el.nextElementSibling?.classList.remove('cat-emoji-hidden')
                    }}
                  />
                ) : null}
                <span className={`cat-emoji-fallback${cat.image_url ? ' cat-emoji-hidden' : ''}`}>
                  {CAT_EMOJI[cat.name] ?? '🔧'}
                </span>
                {cat.solution_groups.length > 0 && (
                  <span className="cat-badge">{cat.solution_groups[0]}</span>
                )}
              </div>

              <div className="cat-card-body">
                <div className="cat-name">
                  {isLoading ? <span className="cat-loading-text">Loading…</span> : cat.name}
                </div>
                <span className="cat-arrow">→</span>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}
