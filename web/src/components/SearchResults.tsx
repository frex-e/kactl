import { useLayoutEffect } from 'react'
import { filenameQuery } from '../lib/search'
import { descriptionPreview } from '../lib/latex'
import type { Chapter } from '../lib/types'
import type { ReferenceSearch } from '../lib/useReferenceSearch'
import { DocumentLink } from './DocumentLink'

type Props = {
  search: ReferenceSearch
  chapters: Chapter[]
  selected: string
  menu: boolean
}

export function SearchResults({ search, chapters, selected, menu }: Props) {
  const { groups, pending, ids, focused, query } = search
  const term = filenameQuery(query)

  useLayoutEffect(() => {
    if (focused) document.getElementById('hit-' + focused)?.scrollIntoView({ block: 'nearest' })
  }, [focused, menu])

  return (
    <div id="results">
      <div className="nav-title" role="status">
        {pending ? 'Searching…' : ids.length === 1 ? '1 match' : ids.length + ' matches'}
      </div>
      {!pending && !ids.length && <p>No matches. Try a shorter search.</p>}
      {groups.map(({ chapter, hits }) => (
        <section key={chapter}>
          <h2>{chapters.find(c => c.id === chapter)?.title}<small>{hits.length}</small></h2>
          {hits.map(hit => {
            const start = hit.name.toLowerCase().indexOf(term)
            const preview = descriptionPreview(hit.description, 100)
            return (
              <DocumentLink key={hit.id} id={'hit-' + hit.id} to={hit.id}
                aria-current={hit.id === selected ? 'location' : undefined}
                data-focused={hit.id === focused}>
                <span>{start < 0 ? hit.name : <>
                  {hit.name.slice(0, start)}<mark>{hit.name.slice(start, start + term.length)}</mark>
                  {hit.name.slice(start + term.length)}
                </>}</span>
                {preview && <small>{preview}</small>}
              </DocumentLink>
            )
          })}
        </section>
      ))}
    </div>
  )
}
