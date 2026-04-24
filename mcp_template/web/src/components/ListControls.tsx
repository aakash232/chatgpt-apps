interface ListControlsProps {
  search: string
  onSearch: (v: string) => void
  pageSize: number
  onPageSize: (v: number) => void
  totalCount: number
  filteredCount: number
  pageSizeOptions?: number[]
}

const DEFAULT_OPTIONS = [12, 24, 48]

export default function ListControls({
  search,
  onSearch,
  pageSize,
  onPageSize,
  totalCount,
  filteredCount,
  pageSizeOptions = DEFAULT_OPTIONS,
}: ListControlsProps) {
  const isFiltered = search.trim().length > 0

  return (
    <div className="list-controls">
      <div className="list-search-wrap">
        <span className="list-search-icon">⌕</span>
        <input
          className="list-search"
          type="text"
          placeholder="Search models…"
          value={search}
          onChange={e => onSearch(e.target.value)}
          autoComplete="off"
          spellCheck={false}
        />
        {search && (
          <button className="list-search-clear" onClick={() => onSearch('')} aria-label="Clear search">
            ×
          </button>
        )}
      </div>

      <div className="list-controls-right">
        {isFiltered && (
          <span className="list-filter-count">
            {filteredCount} / {totalCount}
          </span>
        )}
        <label className="list-page-size-label">
          <span className="list-page-size-hint">Show</span>
          <select
            className="list-page-size"
            value={pageSize}
            onChange={e => onPageSize(Number(e.target.value))}
          >
            {pageSizeOptions.map(n => (
              <option key={n} value={n}>{n}</option>
            ))}
          </select>
        </label>
      </div>
    </div>
  )
}
