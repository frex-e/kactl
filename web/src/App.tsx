import { useCallback, useEffect, useMemo, useRef, useState } from 'react'
import type { SnippetIndex } from './lib/types'
import { Contents } from './components/Contents'
import { DocumentView } from './components/DocumentView'
import { Icon } from './components/Icon'
import { Search } from './components/Search'
import { DocumentPath } from './components/DocumentLink'
import { useReferenceSearch } from './lib/useReferenceSearch'
import { useReaderPosition } from './lib/useReaderPosition'
import './App.css'

export default function App() {
  const [data, setData] = useState<SnippetIndex>()
  const [error, setError] = useState(false)

  useEffect(() => {
    const controller = new AbortController()
    fetch(import.meta.env.BASE_URL + 'snippets.json', { signal: controller.signal })
      .then(response => {
        if (!response.ok) throw new Error(response.statusText)
        return response.json()
      })
      .then(setData)
      .catch(() => { if (!controller.signal.aborted) setError(true) })
    return () => controller.abort()
  }, [])

  if (error) return <p>Couldn’t load KACTL. <a href="">Retry</a></p>
  return data ? <Reference data={data} /> : <p>Loading KACTL…</p>
}

function readLocation() {
  const path = location.hash.replace(/^#\/?/, '')
  return { id: path.replace(/^all(\/|$)/, ''), all: /^all(\/|$)/.test(path) }
}

function Reference({ data }: { data: SnippetIndex }) {
  const byId = useMemo(() => new Map(data.snippets.map(s => [s.id, s])), [data])
  const [target, setTarget] = useState(readLocation)
  const [pdfOnly, setPdfOnly] = useState(false)
  const search = useReferenceSearch(data, byId, pdfOnly, target.id)
  const [menu, setMenu] = useState(false)
  const [dark, setDark] = useState(() => localStorage.getItem('theme') === 'dark')
  const menuButton = useRef<HTMLButtonElement>(null)
  const all = target.all
  const chapter = data.chapters.find(c => c.id === target.id.split('/')[0]) ?? data.chapters[0]
  const next = data.chapters[data.chapters.indexOf(chapter) + 1]
  const blocks = useMemo(() => data.document.filter(b =>
    (all || b.chapter === chapter.id) && (!pdfOnly || b.type !== 'snippet' || b.includedInPdf)
  ), [data, chapter, all, pdfOnly])

  const { pane, active, rememberPosition } = useReaderPosition(blocks, target)
  const current = active.split('/')[0] || chapter.id

  function clearSearch() {
    search.change('')
    setMenu(false)
  }

  function filterSnippets(value: boolean) {
    rememberPosition(value)
    setPdfOnly(value)
  }

  const { setCursor } = search
  const navigate = useCallback(() => {
    const destination = readLocation()
    if (byId.get(destination.id)?.includedInPdf === false) setPdfOnly(false)
    setCursor(undefined)
    setTarget(destination)
    setMenu(false)
  }, [byId, setCursor])

  useEffect(() => {
    function escape(event: KeyboardEvent) {
      if (event.key === 'Escape' && menu) {
        setMenu(false)
        menuButton.current?.focus()
      }
    }
    window.addEventListener('hashchange', navigate)
    window.addEventListener('keydown', escape)
    return () => {
      window.removeEventListener('hashchange', navigate)
      window.removeEventListener('keydown', escape)
    }
  }, [navigate, menu])

  // A second click on the same fragment doesn't dispatch hashchange.
  function revisit(event: React.MouseEvent) {
    const link = (event.target as Element).closest('a')
    if (!link?.hash || link.hash !== location.hash || event.metaKey || event.ctrlKey || event.shiftKey) return
    event.preventDefault()
    navigate()
  }

  return (
    <DocumentPath value={all ? '#/all/' : '#/'}>
      <div className="app" data-theme={dark ? 'dark' : 'light'} onClick={revisit}>
        <header className="masthead">
          <button className="mobile" ref={menuButton} aria-label="Contents" aria-expanded={menu}
            onClick={() => setMenu(!menu)}><Icon name={menu ? 'close' : 'menu'} /></button>
          <a className="brand" href="#/">
            <svg width="30" height="30" viewBox="0 0 30 30" fill="currentColor" aria-hidden="true">
              <path d="M1 8 15 1l14 7-14 7zM1 15l4-2 10 5 10-5 4 2-14 7zM1 22l4-2 10 5 10-5 4 2-14 7z" />
            </svg>
            KACTL
          </a>
          <Search search={search} onClear={clearSearch}
            onShow={() => setMenu(!!menuButton.current?.offsetWidth)} />
          <a className="pdf" href={import.meta.env.BASE_URL + 'kactl.pdf'} target="_blank" rel="noreferrer" aria-label="Open PDF">
            <Icon name="download" /><span>PDF</span>
          </a>
          <button aria-label={dark ? 'Light mode' : 'Dark mode'} onClick={() => {
            setDark(!dark)
            localStorage.setItem('theme', dark ? 'light' : 'dark')
          }}><Icon name={dark ? 'sun' : 'moon'} /></button>
        </header>
        <aside className={menu ? 'open' : ''}>
          <Contents search={search} selected={target.id} chapters={data.chapters} blocks={blocks} current={current} active={active}
            all={all} onSwitchView={rememberPosition} pdfOnly={pdfOnly} onFilter={filterSnippets} />
        </aside>
        {menu && <button className="mobile backdrop" aria-label="Close contents" onClick={() => setMenu(false)} />}
        <main ref={pane} tabIndex={-1}>
          <DocumentView blocks={blocks} byId={byId} />
          {!all && next &&
            <a className="next" href={'#/' + next.id}>
              {next.title} →</a>}
        </main>
      </div>
    </DocumentPath>
  )
}
