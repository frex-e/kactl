/** Check the real generated reference, including snippets excluded from the PDF. */
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

const server = await createServer({ server: { middlewareMode: true, ws: false }, appType: 'custom' })
try {
  const { highlightCode } = await server.ssrLoadModule('/src/lib/highlight.ts')
  const { DocumentView } = await server.ssrLoadModule('/src/components/DocumentView.tsx')
  const data = JSON.parse(await readFile(new URL('../public/snippets.json', import.meta.url), 'utf8'))
  const byId = new Map(data.snippets.map(s => [s.id, s]))
  for (const block of data.document) {
    const entry = block.type === 'snippet' ? byId.get(block.id) : block
    const html = renderToStaticMarkup(createElement(DocumentView, { blocks: [block], byId }))
    assert(html.includes('data-doc-id="' + block.id + '"'), block.id)
    assert.equal(html.includes('class="source"'), !!entry.code?.trim(), block.id)
    assert.equal(html.includes('class="copy-actions"'), !!entry.code?.trim(), block.id)
    assert.doesNotMatch(html, /<p>\s*<\/p>/, block.id)
    // Literal code may contain TeX syntax. Only check visible prose for leaked commands.
    const prose = html.replace(/<(pre|code|math)\b[^>]*>[\s\S]*?<\/\1>/g, '')
    assert.doesNotMatch(prose, /katex-error|#cc0000|\[object Object\]/, block.id)
    assert.doesNotMatch(prose, /\\(?:tilde|texttt|begin\{|end\{|includegraphics|baselineskip)/, block.id)
    if (entry.code) {
      const plain = highlightCode(entry.code, entry.language)
        .replace(/<[^>]*>/g, '')
        .replaceAll('&lt;', '<').replaceAll('&gt;', '>')
        .replaceAll('&#x27;', "'").replaceAll('&quot;', '"').replaceAll('&amp;', '&')
      assert.equal(plain, entry.code, entry.id)
    }
    if (entry.figure) {
      assert.match(html, /<img [^>]*src="[^"]+"/, entry.id)
      assert.match(html, /alt="[^"]+"/, entry.id)
      assert(!html.includes('alt="' + entry.figure + '"'), entry.id)
    }
  }
  console.log(`Rendered ${data.snippets.length} snippets and ${data.document.length} document blocks`)
} finally {
  await server.close()
}
