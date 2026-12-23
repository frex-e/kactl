# KACTL (Monash team fork)

This is the contest notebook for **A Succulent Chinese Algorithm** (Indra Kusumah-Kasim, Alex Yu, and Parsa Pordastan) at [Monash University](https://www.monash.edu/).
It is a personal/team fork of [KACTL](https://github.com/kth-competitive-programming/kactl), [KTH](https://en.wikipedia.org/wiki/KTH_Royal_Institute_of_Technology)'s ICPC team reference: copy-pasteable C++ for ICPC-style contests. Unlike upstream, this notebook is **not** kept to a 25-page cap.

Two artifacts ship from this repo:

- **Typeset notebook:** [kactl.pdf](https://frex-e.github.io/kactl/kactl.pdf) (rebuilt on every GitHub Pages deploy). A possibly older copy also lives at [kactl.pdf](./kactl.pdf) in this repo.
- **Snippets site:** [frex-e.github.io/kactl](https://frex-e.github.io/kactl/) — a searchable, PDF-like view of the same `content/` tree (chapter order, prose, copy / copy-with-deps).

Local algorithm changes relative to [upstream](https://github.com/kth-competitive-programming/kactl) are listed in [agents/fork.md](./agents/fork.md).

## Where to look

| Path | What |
|---|---|
| [content/](./content/) | Notebook source: chapters, snippets, team page (`content/kactl.tex`) |
| [web/](./web/) | Snippets site (Vite + React). See [web/README.md](./web/README.md) |
| [stress-tests/](./stress-tests/) | Stress tests run by `make test` |
| [agents/](./agents/) | Notes for coding agents working in this repo |
| [agents/fork.md](./agents/fork.md) | Local snippet additions, replacements, and API deltas vs upstream |

`make help` lists build and test targets.

## Aspirations

KACTL algorithms should be: useful, short, fast enough, well tested, and if relevant, readable and easy to modify.
They should *not* be overly generic, since code is manually typed and that just adds overhead.
This fork does not drop snippets just to stay under upstream’s 25-page ICPC limit.

## Customizing KACTL

While KACTL is usable as is, it's also easy to modify if you want to create a personalized copy.
In particular, you may want to change the cover page, or make your own choice of algorithms to include.
You may also want to enable colored syntax highlighting.

Edit [content/kactl.tex](./content/kactl.tex) for the cover, colors and chapter order.
Each chapter's `chapter.tex` orders headings, prose and snippets for **both** views.
Add `\kactlimport{File.h}` to include a snippet. Comment the line to keep the snippet
in that spot on the site while omitting it from print. `make showexcluded` lists
source files with no import line at all.

Write `Usage` as ordinary code, including characters like `&` and `~`. In descriptions,
use backticks for inline code and `$...$` for math. See [the authoring guide](./doc/README)
and [example header](./doc/example.h) for the supported format.

| To do this | Run from the repo root |
|---|---|
| Check metadata, chapter markup, figures and dependencies | `make check` |
| Preview the web reader with automatic updates | `cd web && npm ci && npm run dev` |
| Refresh just the site's data | `make web-index` |
| Preview the PDF in one pass | `make fast` |
| Build the final PDF with running headers, contents and index | `make kactl` |

`make web-pdf` builds the same notebook without the separate test-session sheet.
Both full builds copy the result to `web/public/kactl.pdf`.
To check a listing typed by hand, compare the six-character checksum above
the code with `hash.sh` or `:Hash` in the supplied `.vimrc`. It ignores comments and whitespace.

## Coding style

KACTL uses a relatively terse coding style, with a handful of macros/typedefs defined in the
[template](./content/contest/template.cpp) that help shorten the code.
Line width is 63 chars, with tabs for indentation (tab = 2 spaces in the pdf).

Each algorithm contains a header with the author of the code, the date it
was added, a description of the algorithm, its testing status, and preferably also
source, license and time complexity.

This fork does not keep `kactl.pdf` to upstream’s 25-page ICPC cap.
Occasionally the generated kactl.pdf is committed to the repo for convenience, but not too often because it makes git operations slower.

## Testing

KACTL aims for a high level of confidence in algorithm correctness.
Testing is done both on online judges and (for newer algorithms) with stress tests
that compare output to a more naive algorithm for a large amount of randomly generated cases.
These tests live in the `stress-tests` directory. CI on `main` runs the full suite (`make test`); pull requests run only the tests that depend on the changed files (`make test-relevant`). The CI also verifies that all headers compile (except for an exclude list in `doc/scripts/skip_headers`) and that the latex compiles.

`old-unit-tests` contains a couple of broken unit tests, last touched about ten years ago.

## License

As usual for competitive programming, the licensing situation is a bit unclear.
Many source files are marked with license (we try to go with
[CC0](https://creativecommons.org/share-your-work/public-domain/cc0/)), but many also aren't.
Presumably good will is to be assumed from other authors, though, and in many cases permission should not be needed since the code is not distributed.
To help trace things back, sources and authors are noted in source files.

Everything in `stress-tests` is implicitly CC0, except reference implementations taken from around the Internet.

## Local additions

Local snippet additions and replacements vs upstream are listed in [agents/fork.md](./agents/fork.md).
