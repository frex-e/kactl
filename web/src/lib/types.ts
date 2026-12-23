export type Chapter = {
  id: string
  title: string
}

/** Only the contents of math nodes are TeX. All other text is literal. */
export type RichText = RichNode[]
export type RichNode =
  | string
  | { kind: 'math' | 'display' | 'code'; text: string }
  | { kind: 'strong' | 'em' | 'small'; children: RichText }
  | { kind: 'break' | 'paragraph' }
  | { kind: 'list'; items: RichText[] }
  | { kind: 'table'; rows: RichText[][] }

export type Snippet = {
  id: string
  name: string
  chapter: string
  language: 'cpp' | 'java' | 'python' | 'bash' | 'plaintext'
  figure?: string
  description: RichText
  searchText: string
  usage: string
  time: RichText
  memory: RichText
  status: string
  author: string
  source: string
  dependencies: string[]
  includedInPdf: boolean
  code: string
}

export type HeadingBlock = {
  type: 'heading'
  id: string
  chapter: string
  level: 1 | 2 | 3 | 4
  title: string
  searchText: string
}

export type ProseBlock = {
  type: 'prose'
  id: string
  chapter: string
  figure?: string
  content: RichText
  searchText: string
}

export type SnippetBlock = {
  type: 'snippet'
  id: string
  chapter: string
  includedInPdf: boolean
}

export type DocumentBlock = HeadingBlock | ProseBlock | SnippetBlock

export type SnippetIndex = {
  chapters: Chapter[]
  snippets: Snippet[]
  document: DocumentBlock[]
}
