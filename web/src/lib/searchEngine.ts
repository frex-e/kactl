import MiniSearch from 'minisearch'
import { filenameQuery, tokenizeIndexedText, type SearchRecord } from './search'

const SEARCH_BOOST = { name: 4, title: 4, description: 2, searchText: 2 }

export function createSearchEngine(records: SearchRecord[]): MiniSearch<SearchRecord> {
  const ms = new MiniSearch<SearchRecord>({
    fields: ['name', 'title', 'searchText', 'description', 'usage', 'code', 'id'],
    storeFields: ['id'],
    tokenize: tokenizeIndexedText,
    processTerm: (term) => term.toLowerCase(),
    searchOptions: {
      // Keep query tokenization as MiniSearch default (space/punctuation only).
      // CamelCase splitting is index-side so "segmenttree" still matches
      // LazySegmentTree via the indexed compound, without OR-ing "tree".
      tokenize: MiniSearch.getDefault('tokenize'),
      boost: { ...SEARCH_BOOST },
      prefix: true,
      // A one-letter edit can otherwise turn "tree" into "true" in C++ bodies.
      fuzzy: term => term.length >= 5 ? 0.15 : false,
      processTerm: (term) => term.toLowerCase(),
    },
  })
  ms.addAll(records)
  return ms
}

export function searchDocument(engine: MiniSearch<SearchRecord>, query: string): string[] {
  const q = query.trim()
  if (!q) return []
  const term = filenameQuery(q)
  function exact(id: string) {
    const file = id.split('/').pop()!.toLowerCase()
    return file === term || file.replace(/\.\w+$/, '') === term
  }
  return engine
    .search(q, { combineWith: 'AND' })
    .map((hit) => String(hit.id))
    .sort((a, b) => Number(exact(b)) - Number(exact(a)))
}
