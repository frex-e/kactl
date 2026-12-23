import katex from 'katex'
import { memo, type ReactNode } from 'react'
import type { RichNode, RichText as Content } from '../lib/types'

function render(node: RichNode, key: number): ReactNode {
  if (typeof node === 'string') return node
  switch (node.kind) {
    case 'math':
    case 'display': {
      const displayMode = node.kind === 'display'
      const html = katex.renderToString(node.text, {
        displayMode,
        throwOnError: false,
        strict: 'ignore',
        trust: false,
      })
      const Tag = displayMode ? 'div' : 'span'
      return <Tag key={key} dangerouslySetInnerHTML={{ __html: html }} />
    }
    case 'code': return <code key={key}>{node.text}</code>
    case 'strong': return <strong key={key}>{node.children.map(render)}</strong>
    case 'em': return <em key={key}>{node.children.map(render)}</em>
    case 'small': return <small key={key}>{node.children.map(render)}</small>
    case 'break': return <br key={key} />
    case 'paragraph': return null
    case 'list':
      return <ul key={key}>{node.items.map((item, i) => <li key={i}>{item.map(render)}</li>)}</ul>
    case 'table': {
      const [header, ...rows] = node.rows
      return (
        <div className="table-scroll" key={key}>
          <table>
            <thead><tr>{header.map((cell, i) => <th scope="col" key={i}>{cell.map(render)}</th>)}</tr></thead>
            <tbody>{rows.map((row, i) => (
              <tr key={i}>{row.map((cell, j) => <td key={j}>{cell.map(render)}</td>)}</tr>
            ))}</tbody>
          </table>
        </div>
      )
    }
  }
}

function isBlock(node: RichNode) {
  return typeof node !== 'string' && ['paragraph', 'list', 'table', 'display'].includes(node.kind)
}

/** Stop at the first block or a generous two-line budget. Never split formulas. */
export const Preview = memo(function Preview({ content }: { content: Content }) {
  const line: Content = []
  let remaining = 100
  for (const node of content) {
    if (isBlock(node) || (typeof node !== 'string' && node.kind === 'break')) break
    line.push(node)
    if (typeof node === 'string') remaining -= node.length
    else if ('text' in node) remaining -= node.text.length
    if (remaining <= 0) break
  }
  return line.length ? <small className="preview">{line.map(render)}</small> : null
})

export function RichText({ content, label }: { content: Content; label?: string }) {
  if (!content.length) return null
  const blocks: ReactNode[] = []
  let paragraph: ReactNode[] = label ? [<b key="label">{label} </b>] : []
  function flush() {
    if (paragraph.length) blocks.push(<p key={'p' + blocks.length}>{paragraph}</p>)
    paragraph = []
  }

  for (const [i, node] of content.entries()) {
    if (isBlock(node)) {
      flush()
      blocks.push(render(node, i))
    } else {
      paragraph.push(render(node, i))
    }
  }
  flush()
  return <div className="rich-text">{blocks}</div>
}
