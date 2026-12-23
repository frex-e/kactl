import { Diagram } from './Diagram'
import { DocumentLink } from './DocumentLink'
import { Icon } from './Icon'
import { memo, useEffect, useRef, useState } from 'react'
import type { Snippet } from '../lib/types'
import { LatexText } from './LatexText'
import { unescapeLatexText } from '../lib/latex'
import { copyText, formatSnippetBundle, orderWithDependencies } from '../lib/copy'

function Code({ snippet }: { snippet: Snippet }) {
  const ref = useRef<HTMLPreElement>(null)
  const [html, setHtml] = useState('')
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        import('../lib/highlight').then(({ highlightCode }) => {
          setHtml(highlightCode(snippet.code, snippet.language))
        }).catch(() => {
          // The plain source remains readable if the optional chunk is offline.
        })
        observer.disconnect()
      }
    }, { rootMargin: '240px' })
    observer.observe(ref.current!)
    return () => observer.disconnect()
  }, [snippet])

  const numbers = snippet.code.split('\n').map((_, i) => i + 1).join('\n')
  return (
    <pre ref={ref} className="source">
      <span aria-hidden="true">{numbers}</span>
      {html ? <code dangerouslySetInnerHTML={{ __html: html }} /> : <code>{snippet.code}</code>}
    </pre>
  )
}

function CopyButton({ label, getText }: { label: string; getText: () => string }) {
  const [status, setStatus] = useState('')
  const timer = useRef<number>(0)
  useEffect(() => () => clearTimeout(timer.current), [])

  async function copy() {
    const ok = await copyText(getText())
    setStatus(ok ? 'Copied' : 'Copy failed')
    clearTimeout(timer.current)
    timer.current = window.setTimeout(() => setStatus(''), 1600)
  }

  return (
    <button className="copy" onClick={copy} aria-live="polite">
      <Icon name={status === 'Copied' ? 'check' : 'copy'} />
      <span data-label={label}>{status || label}</span>
    </button>
  )
}

export const SnippetDetail = memo(function SnippetDetail({ snippet, byId }: {
  snippet: Snippet
  byId: Map<string, Snippet>
}) {
  const { dependencies, description, time, memory, usage, status, author } = snippet
  const hasCode = snippet.code.trim().length > 0
  return (
    <article data-doc-id={snippet.id}>
      <header>
        <h2><DocumentLink to={snippet.id}>{snippet.name} <Icon name="link" /></DocumentLink></h2>
        {hasCode && <div className="copy-actions">
          <CopyButton label="Copy" getText={() => snippet.code} />
          {!!dependencies.length && <CopyButton label="Copy with deps"
            getText={() => formatSnippetBundle(orderWithDependencies(snippet, byId))} />}
        </div>}
      </header>
      {!snippet.includedInPdf && <small>Excluded from PDF</small>}
      {snippet.figure && <Diagram name={snippet.figure} />}
      <LatexText text={description} />
      {time && <div><b>Time </b><LatexText text={time} as="span" /></div>}
      {memory && <div><b>Memory </b><LatexText text={memory} as="span" /></div>}
      {usage && <><b>Usage</b><pre>{unescapeLatexText(usage)}</pre></>}
      {!!dependencies.length && <div>
        <b>Dependencies </b>
        {dependencies.map(id => <DocumentLink key={id} to={id}>{byId.get(id)?.name ?? id} </DocumentLink>)}
      </div>}
      {hasCode && <Code snippet={snippet} />}
      {(author || status) && <small>{[author, status].filter(Boolean).join(' · ')}</small>}
    </article>
  )
})
