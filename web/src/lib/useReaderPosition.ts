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
  const offset = useRef<number | null>(null)

  // Before switching reading modes, remember where the current section starts
  // relative to the viewport, including when reading halfway down a long file.
  function rememberPosition() {
    const root = pane.current!
    const item = findItem(root, active)
    if (item) offset.current = item.offsetTop - root.scrollTop
  }

  useLayoutEffect(() => {
    const root = pane.current!
    const item = findItem(root, target.id)
    root.scrollTop = item ? item.offsetTop - (offset.current ?? 30) : 0
    offset.current = null
    root.focus({ preventScroll: true })
  }, [target])

  useLayoutEffect(() => {
    const root = pane.current!
    const items = Array.from(root.querySelectorAll<HTMLElement>('article, .doc-heading'))
    const destination = findItem(root, target.id)
    function track() {
      const atEnd = root.scrollTop + root.clientHeight >= root.scrollHeight - 1
      // Several short sections can share the same maximum scroll position.
      const clamped = atEnd && destination && destination.offsetTop >= root.scrollTop &&
        items.includes(destination)
      let item = items.findLast(el => el.offsetTop <= root.scrollTop + 40)
      if (clamped) item = destination
      else if (atEnd && root.scrollTop > 0) item = items.at(-1)
      setActive(item?.dataset.chapterId ?? item?.dataset.docId ?? '')
    }
    track()
    root.addEventListener('scroll', track)
    return () => root.removeEventListener('scroll', track)
  }, [blocks, target])

  return { pane, active, rememberPosition }
}
