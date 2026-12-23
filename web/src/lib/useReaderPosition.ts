import { useLayoutEffect, useRef, useState } from 'react'
import type { DocumentBlock } from './types'

type Location = { id: string; all: boolean }

function findItem(root: HTMLElement, id: string) {
  const key = CSS.escape(id)
  return root.querySelector<HTMLElement>(`[data-doc-id="${key}"], [data-chapter-id="${key}"]`)
}

export function useReaderPosition(blocks: DocumentBlock[], target: Location) {
  const pane = useRef<HTMLElement>(null)
  const [active, setActive] = useState('')
  const saved = useRef<{ id: string; offset: number } | null>(null)

  // Filtering and changing reading modes can remove entire chapters above us.
  function rememberPosition(pdfOnly = false) {
    const root = pane.current!
    const item = findItem(root, active)
    if (!item) return
    saved.current = { id: active, offset: item.offsetTop - root.scrollTop }
    if (!pdfOnly) return

    // If the current snippet disappears, stay in the same chapter.
    const index = blocks.findIndex(b => b.id === active)
    const current = blocks[index]
    if (current?.type === 'snippet' && !current.includedInPdf) {
      const visible = (b: DocumentBlock) => b.chapter === current.chapter &&
        (b.type !== 'snippet' || b.includedInPdf)
      const next = blocks.slice(index + 1).find(visible) ?? blocks.findLast(visible)
      if (next) saved.current = { id: next.id, offset: 30 }
    }
  }

  useLayoutEffect(() => {
    pane.current!.focus({ preventScroll: true })
  }, [target])

  useLayoutEffect(() => {
    const root = pane.current!
    const content = root.querySelector<HTMLElement>('.document')!
    const items = Array.from(root.querySelectorAll<HTMLElement>('article, .doc-heading'))
    const destination = findItem(root, target.id)
    const start = saved.current ? findItem(root, saved.current.id) : destination
    root.scrollTop = start ? start.offsetTop - (saved.current?.offset ?? 30) : 0
    saved.current = null
    let anchor: { item: HTMLElement; offset: number } | undefined
    let width = content.offsetWidth
    let height = content.offsetHeight
    function track() {
      // Reflow above the viewport can span many chapters in continuous mode.
      // Keep the current section stable across rotation and late font loading.
      if (width !== content.offsetWidth || height !== content.offsetHeight) {
        width = content.offsetWidth
        height = content.offsetHeight
        if (anchor) root.scrollTop = anchor.item.offsetTop - anchor.offset
      }
      const atEnd = root.scrollTop + root.clientHeight >= root.scrollHeight - 1
      // Several short sections can share the same maximum scroll position.
      const clamped = atEnd && destination && destination.offsetTop >= root.scrollTop &&
        items.includes(destination)
      let item = items.findLast(el => el.offsetTop <= root.scrollTop + 40)
      if (clamped) item = destination
      else if (atEnd && root.scrollTop > 0) item = items.at(-1)
      anchor = item && { item, offset: item.offsetTop - root.scrollTop }
      setActive(item?.dataset.chapterId ?? item?.dataset.docId ?? '')
    }
    track()
    const observer = new ResizeObserver(track)
    observer.observe(content)
    root.addEventListener('scroll', track)
    return () => {
      observer.disconnect()
      root.removeEventListener('scroll', track)
    }
  }, [blocks, target])

  return { pane, active, rememberPosition }
}
