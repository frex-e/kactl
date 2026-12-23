import { DocumentLink } from './DocumentLink'
import { useLayoutEffect, useRef, useState } from 'react'
import type { DocumentBlock, Chapter } from '../lib/types'
import type { ReferenceSearch } from '../lib/useReferenceSearch'
import { SearchResults } from './SearchResults'
import { Icon } from './Icon'

type Props = {
  search: ReferenceSearch
  selected: string
  chapters: Chapter[]
  blocks: DocumentBlock[]
  current: string
  active: string
  all: boolean
  pdfOnly: boolean
  onSwitchView: () => void
  onFilter: (value: boolean) => void
}

export function Contents({
  search, selected, chapters, blocks, current, active, all, pdfOnly, onSwitchView, onFilter,
}: Props) {
  const [collapsed, setCollapsed] = useState(false)
  const nav = useRef<HTMLElement>(null)
  useLayoutEffect(() => setCollapsed(false), [current])
  // Reveal the current link when the sidebar first appears or changes size,
  // including a mobile drawer becoming a permanent desktop sidebar.
  const focused = search.searching ? search.focused : active
  useLayoutEffect(() => {
    const root = nav.current!
    const selector = search.searching ? '[data-focused=true]' : '[aria-current]'
    const observer = new ResizeObserver(() => {
      root.querySelector(selector)?.scrollIntoView({ block: 'nearest' })
    })
    observer.observe(root)
    return () => observer.disconnect()
  }, [focused, collapsed, search.searching])

  return (
    <nav ref={nav} aria-label="Contents">
      {search.searching ? (
        <SearchResults search={search} chapters={chapters} selected={selected} />
      ) : <>
        <div className="nav-title">Contents</div>
        {chapters.map(({ id, title }, i) => (
          <div key={id}>
            <div className="chapter" data-current={current === id}>
              <DocumentLink to={id} onClick={() => setCollapsed(false)}
                aria-current={current === id && (collapsed || active === id) ? 'location' : undefined}>
                <span>{String(i + 1).padStart(2, '0')}</span>{title}
                {current !== id && <Icon name="arrow" />}
              </DocumentLink>
              {current === id && (
                <button aria-expanded={!collapsed} aria-label={title + ' outline'}
                  onClick={() => setCollapsed(!collapsed)}><Icon name="arrow" /></button>
              )}
            </div>
            {current === id && !collapsed && <div className="outline">
              {blocks.map(b => {
                if (b.chapter !== id || b.type === 'prose' || (b.type === 'heading' && b.level === 1)) return null
                return (
                  <DocumentLink key={b.id} to={b.id} aria-current={b.id === active ? 'location' : undefined}>
                    {b.type === 'heading' ? <strong>{b.title}</strong> : b.id.slice(id.length + 1)}
                  </DocumentLink>
                )
              })}
            </div>}
          </div>
        ))}
      </>}
      <div className="filters">
        <a href={(all ? '#/' : '#/all/') + (active || current)} onClick={event => {
          if (!event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) onSwitchView()
        }}>
          {all ? 'View current chapter' : 'View all chapters'}
        </a>
        <label><input type="checkbox" checked={pdfOnly} onChange={e => onFilter(e.target.checked)} />
          PDF snippets only</label>
      </div>
    </nav>
  )
}
