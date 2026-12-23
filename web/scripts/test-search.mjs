import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { createServer } from 'vite'

const server = await createServer({ server: { middlewareMode: true, ws: false }, appType: 'custom' })
try {
  const { toSearchRecords } = await server.ssrLoadModule('/src/lib/search.ts')
  const { createSearchEngine, searchDocument } = await server.ssrLoadModule('/src/lib/searchEngine.ts')
  const data = JSON.parse(await readFile(new URL('../public/snippets.json', import.meta.url), 'utf8'))
  const records = toSearchRecords(data)
  const engine = createSearchEngine(records)
  const constants = records.filter(r => r.name === 'Mathematical constants')
  assert.equal(constants.length, 1)
  assert.equal(searchDocument(engine, 'egamma')[0], constants[0].id)
  assert.equal(constants[0].kind, 'heading')
  const sat = records.find(r => r.id === 'graph/2sat.h')
  assert.match(sat.searchText, /~x/)
  assert.doesNotMatch(sat.searchText, /\\texttt|\[object Object\]/)
  assert(searchDocument(engine, 'bit inversions').includes(sat.id))
  assert(searchDocument(engine, 'atMostOne').includes(sat.id))
  for (const query of ['segmenttree', 'segment tree', 'segtree']) {
    const hits = searchDocument(engine, query)
    assert.equal(hits[0], 'data-structures/SegmentTree.h', query)
    assert(hits.includes('data-structures/LazySegmentTree.h'))
    assert(hits.includes('various/PersistentSegmentTree.h'))
    assert(!hits.includes('geometry/OnSegment.h'))
    assert(!hits.includes('strings/SuffixTree.h'))
  }
  console.log('Search tests passed')
} finally {
  await server.close()
}
