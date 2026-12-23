# KACTL web snippets

The reader and PDF use the same chapters, headings, prose, figures and code.
The Python generator sends structured text to React. Only math goes through
KaTeX. See [the authoring guide](../doc/README) for supported markup.

Search matches snippet names, descriptions, code, and chapter headings/prose.
Press `/` or `Ctrl/Cmd+K` to search, use the arrow keys to select a result,
and press Enter to open it. Matches stay grouped by chapter in the sidebar.
Use J and K outside the input to step forward and back through the matches.
Escape clears the query and returns to the outline. The reader opens one
chapter at a time. **View all chapters** switches to a continuous document.
The default view includes all snippets. The **PDF snippets only** filter
applies to both the reader and search.

## Local development

Run these commands from `web/` with Node 22, npm, Python and Make available.

```bash
npm ci
npm run dev
```

`predev` and `prebuild` run `make -C .. web-index` to generate
`public/snippets.json` without TeX or a compiler. Saving a file under
`content/` refreshes the development reader. If validation fails, the
overlay shows the source error and the last valid JSON stays in place.

The toolbar opens `public/kactl.pdf`. Setup copies the repository PDF when
it is newer or the public copy is missing. Run `make web-pdf` from the
repository root for a freshly typeset copy.

## Verification

`npm run lint` checks the source. `npm test` renders every document block,
checks math, figures, search and syntax highlighting, and compiles copied
dependency bundles using GCC. `npm run build` runs TypeScript and Vite.

## Production build

```bash
npm run build
```

Output is `web/dist/`. Default Vite `base` is `/kactl/` for GitHub project Pages
(`https://<user>.github.io/kactl/`). For a custom domain or root deploy:

```bash
VITE_BASE=/ npm run build
```

## GitHub Pages

The workflow `.github/workflows/pages.yml` typesets `kactl.pdf` with `make web-pdf`,
builds this app, and deploys `web/dist` (including the PDF at `kactl.pdf`).
Enable **Settings → Pages → Build and deployment → Source: GitHub Actions**.

## Diagrams

The web reader uses 400-pixel PNG renders of the source PDFs. When replacing
a diagram, regenerate its matching image from the repository root with Poppler.
For example, to refresh the spherical coordinates diagram, run

```bash
pdftoppm -singlefile -scale-to 400 -png content/math/sphericalCoordinates.pdf web/src/figures/sphericalCoordinates
```

New diagrams also need alternative text in `src/components/Diagram.tsx`.
