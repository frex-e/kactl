import hljs from 'highlight.js/lib/core'
import cpp from 'highlight.js/lib/languages/cpp'
import java from 'highlight.js/lib/languages/java'
import bash from 'highlight.js/lib/languages/bash'
import python from 'highlight.js/lib/languages/python'
import plaintext from 'highlight.js/lib/languages/plaintext'

// Tokenize only the directive and name so macro bodies retain normal C++ colors.
hljs.registerLanguage('cpp', api => {
  const language = cpp(api)
  language.contains.unshift(
    {
      match: [/#\s*define\b/, /\s+/, /[a-zA-Z_]\w*/],
      scope: { 1: 'meta', 3: 'title' },
    },
    {
      scope: 'type',
      match: /\b(?:vector|pair|array|tuple|map|set|unordered_map|unordered_set|queue|priority_queue|stack|deque|bitset|string|ll|vi|pii)\b/,
    },
  )
  return language
})
hljs.registerLanguage('java', java)
hljs.registerLanguage('bash', bash)
hljs.registerLanguage('python', python)
hljs.registerLanguage('plaintext', plaintext)

export function highlightCode(code: string, language: string): string {
  try {
    return hljs.highlight(code, { language }).value
  } catch {
    return hljs.highlight(code, { language: 'plaintext' }).value
  }
}
