import { Diagram } from './Diagram'
import { memo } from 'react'
import type { DocumentBlock, Snippet } from '../lib/types'
import { LatexText } from './LatexText'
import { SnippetDetail } from './SnippetViews'

const HEADING_TAG = {
  1: 'h1',
  2: 'h2',
  3: 'h3',
  4: 'h4',
} as const

/** Memoized so search-box keystrokes in App do not re-typeset the document. */
export const DocumentView = memo(function DocumentView({
  blocks,
  byId,
}: {
  blocks: DocumentBlock[]
  byId: Map<string, Snippet>
}) {
  const counts = new Map<string, number>()
  for (const block of blocks) {
    if (block.type === 'snippet') counts.set(block.chapter, (counts.get(block.chapter) ?? 0) + 1)
  }
  return (
    <div className="document">
      {blocks.map((block) => {
        if (block.type === 'heading') {
          const Tag = HEADING_TAG[block.level]
          const count = counts.get(block.chapter)
          return (
            <Tag
              key={block.id}
              className={`doc-heading doc-h${block.level}`}
              data-doc-id={block.id}
              data-chapter-id={block.level === 1 ? block.chapter : undefined}
            >
              <LatexText text={block.title} as="span" />
              {block.level === 1 && count && (
                <small>{count} {count === 1 ? 'snippet' : 'snippets'}</small>
              )}
            </Tag>
          )
        }
        if (block.type === 'prose') {
          return (
            <section key={block.id} className="doc-prose" data-doc-id={block.id}>
              {block.figure && <Diagram name={block.figure} />}
              <LatexText text={block.latex} className="doc-prose-body" />
            </section>
          )
        }
        const snippet = byId.get(block.id)
        if (!snippet) return null
        return (
          <SnippetDetail
            key={block.id}
            snippet={snippet}
            byId={byId}
          />
        )
      })}
    </div>
  )
})
