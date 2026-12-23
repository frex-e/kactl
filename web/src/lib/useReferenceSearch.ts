import { useMemo, useState } from 'react'
import { toSearchRecords, type SearchRecord } from './search'
import type { SnippetIndex } from './types'
import { useDocumentSearch } from './useDocumentSearch'

export function useReferenceSearch(data: SnippetIndex, pdfOnly: boolean, selected: string) {
  const [query, setQuery] = useState('')
  const [cursor, setCursor] = useState<string>()
  const records = useMemo(() => toSearchRecords(data), [data])
  const lookup = useMemo(() => new Map(records.map(r => [r.id, r])), [records])
  const excluded = useMemo(() => new Set(data.snippets.filter(s => !s.includedInPdf).map(s => s.id)), [data])
  const { hitIds, pending } = useDocumentSearch(records, query)

  // The best hit determines the first chapter. Keep keyboard order identical to the sidebar.
  const groups = useMemo(() => {
    const chapters = new Map<string, SearchRecord[]>()
    if (!pending) {
      for (const id of hitIds) {
        const hit = lookup.get(id)
        if (!hit || (pdfOnly && excluded.has(id))) continue
        if (!chapters.has(hit.chapter)) chapters.set(hit.chapter, [])
        chapters.get(hit.chapter)!.push(hit)
      }
    }
    return Array.from(chapters, ([chapter, hits]) => ({ chapter, hits }))
  }, [hitIds, lookup, excluded, pdfOnly, pending])
  const ids = useMemo(() => groups.flatMap(group => group.hits.map(hit => hit.id)), [groups])
  const index = ids.indexOf(cursor ?? selected)

  function change(value: string) {
    setQuery(value)
    setCursor('')
  }

  function step(direction: number) {
    if (!ids.length) return
    const from = index < 0 && direction < 0 ? 0 : index
    return ids[(from + direction + ids.length) % ids.length]
  }

  return {
    query, change, pending, groups, ids, step, index, setCursor,
    searching: !!query.trim(),
    focused: ids[Math.max(index, 0)],
  }
}

export type ReferenceSearch = ReturnType<typeof useReferenceSearch>
