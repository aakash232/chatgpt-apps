import { useMemo, useState } from 'react'
import type { BrowseEquipmentResult, EquipmentClassSummary } from '../types'
import { makePlaceholder } from '../utils/placeholder'
import { useNavigation } from '../context/NavigationContext'
import AskGptButton from '../components/AskGptButton'
import ListControls from '../components/ListControls'
import PaginationBar from '../components/PaginationBar'

const DEFAULT_PAGE_SIZE = 12
const PAGE_SIZE_OPTIONS = [12, 24, 48]
const ASK_GPT_NAME_LIMIT = 20

export default function EquipmentResults({ data }: { data: BrowseEquipmentResult }) {
  const { navigate, canGoBack, back } = useNavigation()
  const [loading, setLoading] = useState<number | null>(null)
  const [search, setSearch] = useState('')
  const [pageSize, setPageSize] = useState(DEFAULT_PAGE_SIZE)
  const [page, setPage] = useState(1)

  const items = data.items ?? []

  const filtered = useMemo(() => {
    const q = search.trim().toLowerCase()
    if (!q) return items
    return items.filter(item =>
      item.name.toLowerCase().includes(q) ||
      item.category_name_hierarchy.some(c => c.toLowerCase().includes(q))
    )
  }, [items, search])

  const totalPages = Math.max(1, Math.ceil(filtered.length / pageSize))
  const safePage = Math.min(page, totalPages)
  const pageItems = filtered.slice((safePage - 1) * pageSize, safePage * pageSize)

  const handleSearch = (v: string) => { setSearch(v); setPage(1) }
  const handlePageSize = (v: number) => { setPageSize(v); setPage(1) }

  const handleCard = async (id: number) => {
    if (loading !== null) return
    setLoading(id)
    await navigate('get_equipment_details', { equipment_class_id: id })
    setLoading(null)
  }

  const askGptNames = filtered.slice(0, ASK_GPT_NAME_LIMIT).map(i => i.name)
  const askGptMessage =
    `I'm browsing ${filtered.length} model${filtered.length === 1 ? '' : 's'} in ` +
    `"${data.category_name}"${search ? ` matching "${search}"` : ''}. ` +
    `The options include: ${askGptNames.join(', ')}` +
    (filtered.length > ASK_GPT_NAME_LIMIT ? ` and ${filtered.length - ASK_GPT_NAME_LIMIT} more` : '') +
    `. Can you compare these, recommend the best fit for a typical job, or explain the differences?`

  return (
    <div className="page">
      {canGoBack && (
        <button className="back-btn" onClick={back}>← Back</button>
      )}

      <div className="page-header">
        <div className="page-header-left">
          <div className="page-title">{data.category_name || 'Equipment'}</div>
          <div className="page-subtitle">
            {items.length > 0
              ? `${items.length} model${items.length === 1 ? '' : 's'} available`
              : data.message || 'No items found'}
          </div>
        </div>
      </div>

      {items.length === 0 ? (
        <div className="empty-state">{data.message || 'No equipment found.'}</div>
      ) : (
        <>
          <ListControls
            search={search}
            onSearch={handleSearch}
            pageSize={pageSize}
            onPageSize={handlePageSize}
            totalCount={items.length}
            filteredCount={filtered.length}
            pageSizeOptions={PAGE_SIZE_OPTIONS}
          />

          {filtered.length === 0 ? (
            <div className="empty-state">No models match "{search}".</div>
          ) : (
            <>
              <div className="eq-grid">
                {pageItems.map(item => (
                  <EquipmentCard
                    key={item.equipment_class_id}
                    item={item}
                    isBusy={loading === item.equipment_class_id}
                    onClick={() => handleCard(item.equipment_class_id)}
                  />
                ))}
              </div>

              <PaginationBar
                page={safePage}
                totalPages={totalPages}
                onPage={setPage}
              />
            </>
          )}

          <AskGptButton
            message={askGptMessage}
            label="💬 Ask GPT to help compare"
          />
        </>
      )}
    </div>
  )
}

function EquipmentCard({ item, isBusy, onClick }: {
  item: EquipmentClassSummary
  isBusy: boolean
  onClick: () => void
}) {
  const breadcrumb = item.category_name_hierarchy.join(' › ')
  return (
    <div className={`eq-card${isBusy ? ' eq-busy' : ''}`} onClick={onClick}>
      <div className="eq-img-wrap">
        <img
          src={item.image_url}
          alt={item.name}
          loading="lazy"
          onError={e => {
            ;(e.target as HTMLImageElement).src = makePlaceholder(
              item.category_name_hierarchy[0] ?? item.category_name,
              String(item.equipment_class_id),
            )
          }}
        />
        <div className="eq-img-overlay" />
      </div>

      <div className="eq-body">
        <div className="eq-name">{item.name}</div>
        <div className="eq-sub">{breadcrumb}</div>
        <div className="eq-cta-row">
          <span className="eq-view-label">View details →</span>
          {isBusy && <span className="eq-loading-label">Loading…</span>}
        </div>
      </div>
    </div>
  )
}
