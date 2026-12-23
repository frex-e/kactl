import { useMemo, useState } from 'react'
import { toSearchRecords, type SearchRecord } from './search'
import type { RichText, Snippet, SnippetIndex } from './types'
import { useDocumentSearch } from './useDocumentSearch'

type SearchHit = Pick<SearchRecord, 'name' | 'id'> & { description?: RichText }

export function useReferenceSearch(data: SnippetIndex, byId: Map<string, Snippet>, pdfOnly: boolean, selected: string) {
  const [query, setQuery] = useState('')
  const [cursor, setCursor] = useState<string>()
  const records = useMemo(() => toSearchRecords(data), [data])
  const lookup = useMemo(() => new Map(records.map(r => [r.id, r])), [records])
  const { hitIds, pending } = useDocumentSearch(records, query)

  // The best hit determines the first chapter. Keep keyboard order identical to the sidebar.
  const groups = useMemo(() => {
    const chapters = new Map<string, SearchHit[]>()
    if (!pending) {
      for (const id of hitIds) {
        const hit = lookup.get(id)
        const snippet = byId.get(id)
        if (!hit || (pdfOnly && snippet?.includedInPdf === false)) continue
        if (!chapters.has(hit.chapter)) chapters.set(hit.chapter, [])
        chapters.get(hit.chapter)!.push({ id, name: hit.name, description: snippet?.description })
      }
    }
    return Array.from(chapters, ([chapter, hits]) => ({ chapter, hits }))
  }, [hitIds, lookup, byId, pdfOnly, pending])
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
