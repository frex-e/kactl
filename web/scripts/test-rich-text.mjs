/** Exercise the web renderer without running the notebook preprocessor. */
import assert from 'node:assert/strict'
import { createElement } from 'react'
import { renderToStaticMarkup } from 'react-dom/server'
import { createServer } from 'vite'

const server = await createServer({ server: { middlewareMode: true, ws: false }, appType: 'custom' })
try {
  const { RichText, Preview } = await server.ssrLoadModule('/src/components/RichText.tsx')
  const render = (content, label) => renderToStaticMarkup(createElement(RichText, { content, label }))

  assert.equal(render([], 'Memory'), '')
  const inline = render([
    'Compare x < y & ',
    { kind: 'code', text: 'mat[a][b]--' },
    { kind: 'break' },
    { kind: 'strong', children: ['keep ', { kind: 'em', children: ['going'] }] },
    { kind: 'paragraph' },
    { kind: 'code', text: '<img src=x> ~3 a_b {i}' },
  ])
  assert.match(inline, /Compare x &lt; y &amp; <code>mat\[a\]\[b\]--<\/code>/)
  assert.match(inline, /<br\/><strong>keep <em>going<\/em><\/strong><\/p><p>/)
  assert.match(inline, /<code>&lt;img src=x&gt; ~3 a_b \{i\}<\/code>/)

  const math = render([{ kind: 'math', text: 'O(n \\log n)' }], 'Time')
  assert.match(math, /<b>Time <\/b>/)
  assert.match(math, /class="katex"/)
  assert.doesNotMatch(math, /katex-error|katex-display/)
  assert.doesNotMatch(render([{ kind: 'math', text: '\\href{https://example.org}{x}' }]), /<a /)

  const blocks = render([
    'Definition',
    { kind: 'display', text: '\\frac{n}{2}' },
    { kind: 'table', rows: [[['n'], ['n!']], [['2'], [{ kind: 'small', children: ['2'] }]]] },
    { kind: 'list', items: [['one'], ['two']] },
  ])
  assert.match(blocks, /<p>Definition<\/p>/)
  assert.match(blocks, /class="katex-display"/)
  assert.match(blocks, /<thead><tr><th scope="col">n<\/th>/)
  assert.match(blocks, /<tbody><tr><td>2<\/td><td><small>2<\/small><\/td>/)
  assert.match(blocks, /<ul><li>one<\/li><li>two<\/li><\/ul>/)
  const preview = renderToStaticMarkup(createElement(Preview, {
    content: ['Use ', { kind: 'code', text: 'a[i]--' }, ' for ', { kind: 'math', text: 'i < n' },
      { kind: 'break' }, 'Another line', { kind: 'display', text: 'x' }],
  }))
  assert.match(preview, /<code>a\[i\]--<\/code>/)
  assert.match(preview, /class="katex"/)
  assert.doesNotMatch(preview, /Another line|katex-display/)
  console.log('Rich text tests passed')
} finally {
  await server.close()
}
