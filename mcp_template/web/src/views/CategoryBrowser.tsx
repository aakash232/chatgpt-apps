import { useState } from 'react'
import type { ListCategoriesResult } from '../types'
import { CAT_EMOJI } from '../constants/categoryEmojis'
import { useNavigation } from '../context/NavigationContext'

export default function CategoryBrowser({ data }: { data: ListCategoriesResult }) {
  const { navigate } = useNavigation()
  const [loading, setLoading] = useState<string | null>(null)

  const handleClick = async (name: string) => {
    if (loading) return
    setLoading(name)
    await navigate('search_equipment', { category: name, limit: 12 })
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
          const isLoading = loading === cat.name
          return (
            <div
              key={cat.name}
              className={`cat-card${isLoading ? ' cat-loading' : ''}`}
              onClick={() => handleClick(cat.name)}
            >
              <div className="cat-card-top">
                <span className="cat-emoji">{CAT_EMOJI[cat.name] ?? '🔧'}</span>
                <span className="cat-count">{cat.count}</span>
              </div>
              <div className="cat-name">
                {isLoading ? <span className="cat-loading-text">Loading…</span> : cat.name}
              </div>
              <span className="cat-arrow">→</span>
            </div>
          )
        })}
      </div>

      <p className="cat-footer">{data.total_items} items in active demo catalog</p>
    </div>
  )
}
