interface PaginationBarProps {
  page: number
  totalPages: number
  onPage: (p: number) => void
}

/** Returns page numbers and '…' sentinels to render. */
function buildWindow(page: number, total: number): (number | '…')[] {
  if (total <= 7) return Array.from({ length: total }, (_, i) => i + 1)

  const show = new Set<number>([1, total, page - 1, page, page + 1].filter(p => p >= 1 && p <= total))
  const sorted = Array.from(show).sort((a, b) => a - b)

  const result: (number | '…')[] = []
  for (let i = 0; i < sorted.length; i++) {
    if (i > 0 && sorted[i] - sorted[i - 1] > 1) result.push('…')
    result.push(sorted[i])
  }
  return result
}

export default function PaginationBar({ page, totalPages, onPage }: PaginationBarProps) {
  if (totalPages <= 1) return null

  const window = buildWindow(page, totalPages)

  return (
    <div className="pagination">
      <button
        className="pg-btn pg-btn--nav"
        onClick={() => onPage(page - 1)}
        disabled={page === 1}
      >
        ←
      </button>

      {window.map((item, i) =>
        item === '…' ? (
          <span key={`ellipsis-${i}`} className="pg-ellipsis">…</span>
        ) : (
          <button
            key={item}
            className={`pg-btn${item === page ? ' pg-btn--active' : ''}`}
            onClick={() => onPage(item)}
          >
            {item}
          </button>
        )
      )}

      <button
        className="pg-btn pg-btn--nav"
        onClick={() => onPage(page + 1)}
        disabled={page === totalPages}
      >
        →
      </button>
    </div>
  )
}
