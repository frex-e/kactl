# Agent notes

This directory is for coding agents working in this repo. Humans can start at the root [README](../README.md). Cursor always loads root [AGENTS.md](../AGENTS.md); read the files here when the task needs more than the three `make` commands.

The project builds a PDF and a static reader. Prefer `Makefile` targets (`make help`) for notebook and algorithm work. The optional Vite preview is useful when checking the reader.

## Directory map

| Path | Role |
|---|---|
| `content/` | Notebook source. One subdirectory per chapter; `content/kactl.tex` is the root TeX file (team page, chapter order). |
| `content/tex/` | Print layout and running headers in `kactlpkg.sty`. |
| `texmf/` | Vendored Inconsolata (zi4) typewriter font. `make` sets `TEXMFHOME` here. |
| `tools/kactl/` | Parse and validate a shared document, then emit chapter TeX and web JSON. |
| `web/` | Searchable reader. `make web-index` refreshes `web/public/snippets.json`. |
| `stress-tests/` | Stress tests (`make test`). Utilities in `stress-tests/utilities/`. |
| `doc/scripts/` | Compile/test helpers (`compile-all.sh`, `run-all.sh`, `cxx.sh`, `skip_headers`). |
| `.github/workflows/` | `ccpp.yml` checks the PDF, site and C++. `pages.yml` deploys the reader and PDF. |
| `old-unit-tests/` | Dead. Untouched for ~10 years; not wired into Make or CI. Ignore it. |

## Golden rules

- Use `make kactl` / `make fast` / `make web-pdf` / `make preprocess` / `make test-compiles` / `make test` / `make test-relevant` from the repo root.
- `make kactl` and `make web-pdf` rewrite repo-root `kactl.pdf` and copy it to `web/public/kactl.pdf`. Dirty `kactl.pdf` is expected — **do not commit that churn** unless the task is to ship an updated PDF. `web/public/kactl.pdf` and `web/public/snippets.json` are gitignored.
- Do not treat `web/` as something that must be “served” for algorithm or PDF work. The snippets site is a static SPA; see [web.md](web.md) only when changing it.
- Do not blindly copy [upstream KACTL](https://github.com/kth-competitive-programming/kactl). This fork has branding, snippet, and API deltas — [fork.md](fork.md).
- This fork does **not** keep the 25-page ICPC notebook cap. Include useful snippets even if the PDF grows.

## When to read what

- Adding or editing a snippet / chapter TeX: [content.md](content.md)
- Building the PDF, compiling headers, running stress tests, CI: [verify.md](verify.md)
- Snippets site, search, copy-with-deps: [web.md](web.md)
- How this fork differs from upstream: [fork.md](fork.md)
