/** Check the real generated reference, including snippets excluded from the PDF. */
import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

const server = await createServer({ server: { middlewareMode: true, ws: false }, appType: 'custom' })
try {
  const { latexToHtml, unescapeLatexText } = await server.ssrLoadModule('/src/lib/latex.ts')
  const { highlightCode } = await server.ssrLoadModule('/src/lib/highlight.ts')
  const { Diagram } = await server.ssrLoadModule('/src/components/Diagram.tsx')
  const { SnippetDetail } = await server.ssrLoadModule('/src/components/SnippetViews.tsx')
  const data = JSON.parse(await readFile(new URL('../public/snippets.json', import.meta.url), 'utf8'))
  const byId = new Map(data.snippets.map(s => [s.id, s]))
  for (const snippet of data.snippets) {
    const html = renderToStaticMarkup(createElement(SnippetDetail, { snippet, byId }))
    const hasCode = !!snippet.code.trim()
    assert.equal(html.includes('class="source"'), hasCode, snippet.id)
    assert.equal(html.includes('class="copy-actions"'), hasCode, snippet.id)
  }
  for (const entry of [...data.document, ...data.snippets]) {
    if (entry.code) {
      const plain = highlightCode(entry.code, entry.language)
        .replace(/<[^>]*>/g, '')
        .replaceAll('&lt;', '<').replaceAll('&gt;', '>')
        .replaceAll('&#x27;', "'").replaceAll('&quot;', '"').replaceAll('&amp;', '&')
      assert.equal(plain, entry.code, entry.id)
    }
    if (entry.figure) {
      const image = renderToStaticMarkup(createElement(Diagram, { name: entry.figure }))
      assert.match(image, /<img [^>]*src="[^"]+"/, entry.id)
      assert.match(image, /alt="[^"]+"/, entry.id)
      assert(!image.includes(`alt="${entry.figure}"`), entry.id)
    }
    for (const text of [entry.latex, entry.title, entry.description, entry.time, entry.memory]) {
      if (!text) continue
      const html = latexToHtml(text)
      assert.doesNotMatch(html, /katex-error|#cc0000|\\baselineskip/, entry.id)
      assert.doesNotMatch(html.replace(/<math[\s\S]*?<\/math>/g, ''), /\\tilde/, entry.id)
    }
    if (entry.usage) assert.doesNotMatch(unescapeLatexText(entry.usage), /\\tilde/, entry.id)
  }
  console.log(`Rendered ${data.snippets.length} snippets and ${data.document.length} document blocks`)
} finally {
  await server.close()
}
