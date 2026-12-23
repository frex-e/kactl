# Snippets site

The static Vite and React reader lives in `web/`. See [the site README](../web/README.md) for setup, deployment and diagrams.

## Shared pipeline

- [pipeline.py](../tools/kactl/pipeline.py) reads `content/kactl.tex`, chapter files and snippets into the same ordered document used by the PDF. [richtext.py](../tools/kactl/richtext.py) owns the supported markup.
- [emit_json.py](../tools/kactl/emit_json.py) writes `web/public/snippets.json`. The `document` array gives reading order. The `snippets` array holds code and metadata keyed by ID. Commented and unlisted snippets have `includedInPdf: false`.
- [types.ts](../web/src/lib/types.ts) describes the wire format. [RichText.tsx](../web/src/components/RichText.tsx) renders structured nodes for the reader and search previews. Only math nodes go through KaTeX. Keep literal code and usage separate from markup.
- `npm run dev` and `npm run build` refresh the JSON via `make web-index` and copy a newer root PDF when available. Vite refreshes the reader after `content/` changes. Run `make web-pdf` at the repo root for a new PDF. The public JSON and PDF are generated files.

## Behavior

- [search.ts](../web/src/lib/search.ts) indexes filenames, usage, code, descriptions, chapter headings and prose. The [worker](../web/src/lib/search.worker.ts) runs MiniSearch. Keep [DocumentView](../web/src/components/DocumentView.tsx) memoized so typing does not repeatedly typeset the document.
- Search splits compound identifiers so `segmenttree` finds `LazySegmentTree` and `PersistentSegmentTree`.
- [copy.ts](../web/src/lib/copy.ts) walks quoted include dependencies in topological order. `npm run test:copy` compiles and runs copied bundles through those helpers with GCC.
- `#/<id>` opens a chapter, heading or snippet. `#/all/<id>` opens the continuous reader. The default view shows all snippets. **PDF snippets only** filters both the reader and search. A direct link to an excluded snippet reveals it.

## Review

From `web/`, run `npm ci`, `npm run lint`, `npm test` and `npm run build`.
For visual changes, use `npm run dev` to check both themes and narrow screens.
Long formulas, tables and source code should scroll within their own blocks.
Check reading position after screen rotation, mode changes and filtering.
