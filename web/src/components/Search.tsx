import { useEffect, useRef } from 'react'
import type { ReferenceSearch } from '../lib/useReferenceSearch'
import { Icon } from './Icon'

type Props = {
  search: ReferenceSearch
  onShow: () => void
  onClear: () => void
}

function openMatch(id?: string) {
  if (id) document.getElementById('hit-' + id)?.click()
}

export function Search({ search, onShow, onClear }: Props) {
  const { query, change, ids, index, focused, step, setCursor, searching } = search
  const input = useRef<HTMLInputElement>(null)

  const singleMatchOpen = ids.length === 1 && index === 0

  useEffect(() => {
    function shortcut(event: KeyboardEvent) {
      if (event.isComposing || event.altKey || event.defaultPrevented) return
      const typing = event.target === input.current
      if (event.key === 'Escape') {
        onClear()
        input.current?.blur()
      } else if ((event.key === '/' && !typing) ||
        ((event.metaKey || event.ctrlKey) && event.key === 'k')) {
        event.preventDefault()
        input.current?.select()
      } else if (searching && !typing && !event.ctrlKey && !event.metaKey &&
        (event.key === 'j' || event.key === 'k')) {
        event.preventDefault()
        openMatch(step(event.key === 'j' ? 1 : -1))
      }
    }
    window.addEventListener('keydown', shortcut)
    return () => window.removeEventListener('keydown', shortcut)
  }, [onClear, searching, step])

  return (
    <div className="search" data-searching={searching}>
      <Icon name="search" />
      <input ref={input} aria-label="Search reference" aria-controls={searching ? 'results' : undefined}
        placeholder="Search snippets and text" value={query} autoComplete="off" spellCheck={false}
        onFocus={() => { if (searching) onShow() }}
        onChange={event => {
          const value = event.target.value
          if (value.trim()) onShow()
          else onClear()
          change(value)
        }}
        onKeyDown={event => {
          if (!focused || event.nativeEvent.isComposing) return
          if (event.key === 'Enter') openMatch(focused)
          if (event.key === 'ArrowDown' || event.key === 'ArrowUp') {
            event.preventDefault()
            const direction = event.key === 'ArrowDown' ? 1 : -1
            setCursor(index < 0 && direction > 0 ? ids[1] ?? ids[0] : step(direction))
          }
        }} />
      {searching && ids.length > 0 && <>
        <small>{index < 0 ? ids.length : `${index + 1}/${ids.length}`}</small>
        <button aria-label="Previous match" title="Previous match (K)" disabled={singleMatchOpen}
          onClick={() => openMatch(step(-1))}><Icon name="up" /></button>
        <button aria-label="Next match" title="Next match (J)" disabled={singleMatchOpen}
          onClick={() => openMatch(step(1))}><Icon name="down" /></button>
      </>}
      {query ? <button aria-label="Clear search" onClick={() => {
        input.current?.focus()
        onClear()
      }}><Icon name="close" /></button> : <kbd>/</kbd>}
    </div>
  )
}
