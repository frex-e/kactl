# AGENTS.md

Longer notes live in [`agents/`](agents/README.md) (content, tests, snippets site, fork vs upstream). Read those when the task needs more than the commands below.

For snippet bug reviews, follow the [review scope and known issues](agents/content.md#bug-review-scope): valid non-degenerate inputs, defined `inf` bounds respected, and intermediate arithmetic assumed to fit. Large-translation geometry precision is a documented caller responsibility.
Also read the [dismissed findings and accepted limits](agents/content.md#dismissed-findings-and-accepted-limits) before reopening earlier review findings.

## Cursor Cloud specific instructions

The notebook builds a PDF and a static web reader. Prefer the `Makefile`
targets (`make help`). For UI work, `cd web && npm ci && npm run dev` runs
the Vite preview and refreshes it on changes to `content/`.

### Verification from the repository root
- `make check` validates the shared notebook. `make test-preprocess` covers parsing, rendering and stress-test selection.
- `make web-index` refreshes just the web data. `cd web && npm test && npm run build` checks the reader after `npm ci`.
- `make kactl` — build `kactl.pdf` (runs `pdflatex` three times, with `makeindex` before the last pass). `make fast` does a single pass. `make web-pdf` is the same three-pass PDF without `test-session.pdf`, and is what GitHub Pages uses.
- `make test-compiles` — compile-check `content/**/*.h` with the repository skip list.
- `make test` — build and run the stress suite in `stress-tests/`. It raises
  the stack limit via `ulimit -s` for the 2-SAT test.
- `make test-relevant` — same runner, but only tests that depend on files changed vs
  `BASE` (default `origin/main`). PR CI uses this; pushes to `main` still run `make test`.

### Non-obvious notes
- The notebook uses Python 3.9+, TeX Live, GCC and `bc`. Inconsolata is
  vendored in `texmf/`. See [verification notes](agents/verify.md) for packages.
- `make preprocess` writes `build/chapters/*.tex` and `web/public/snippets.json`
  from one document. `pdflatex` runs with shell escape disabled. Running
  headers use the previous pass's `build/latex/kactl.aux`.
- The C++ compiler is auto-detected by `doc/scripts/cxx.sh` (prefers `g++-15/14/13`, falls
  back to `g++`; rejects Apple clang). Override with `CXX=...` if needed. Build uses
  `-std=c++20`.
- On Apple Silicon macOS, `ModMulLL` and `MillerRabin` stress tests fail and `Factor`
  can hang: native `long double` lacks the x87 precision these snippets assume.
  See [Apple Silicon test notes](agents/verify.md#apple-silicon-macos) before
  interpreting local failures; validate their full range on x86-64 Linux/GCC.
- `make kactl` (and `make web-pdf`) rewrite the committed `kactl.pdf` and copy it to
  `web/public/kactl.pdf` for the snippets site. The repo-root PDF showing as dirty is
  expected — do **not** commit that churn unless you intend to update the shipped PDF.
  `web/public/kactl.pdf` and `web/public/snippets.json` are gitignored.
- `old-unit-tests/` is deprecated/broken (untouched for ~10 years) and is not wired into
  Make or CI — ignore it.
