# KACTL web snippets

Static SPA that turns the KACTL `content/` tree into a searchable, PDF-like
document (chapter TeX + snippets in order, full-text search, KaTeX, copy /
copy-with-deps).

Search matches snippet names, descriptions, code, and chapter headings/prose.
Press `/` or `Ctrl/Cmd+K` to search, use the arrow keys to select a result,
and press Enter to open it. Matches stay grouped by chapter in the sidebar.
Use J and K outside the input to step forward and back through the matches.
Escape clears the query and returns to the outline. The reader opens one
chapter at a time. **View all chapters** switches to a continuous document.
The **PDF snippets only** filter applies to both the reader and search.

## Local development

From `web/`:

```bash
npm install
npm run dev
```

`predev` / `prebuild` run `make -C .. preprocess`, which writes `public/snippets.json`
from the repo’s `content/` tree. That JSON is gitignored. They also copy `kactl.pdf`
from the repo root into `public/` when that file exists, so the toolbar **PDF**
link works locally. For a freshly typeset PDF, run `make web-pdf` (or `make kactl`)
from the repo root first.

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
