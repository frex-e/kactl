# Notebook content

Source of truth for the printed notebook and the snippets site is `content/`. One preprocess step (`make preprocess` / `python3 -m tools.kactl preprocess`) turns that tree into listings for `pdflatex` and `web/public/snippets.json` for the site. Changing a snippet usually means touching the `.h` (or `.cpp`/`.py`/…), its `\kactlimport` in `chapter.tex`, and often a stress test.

## Layout

Chapters live in `content/<chapter>/` with a `chapter.tex` that pulls in snippets and prose. PDF chapter order is the `\kactlchapter{...}` list in [content/kactl.tex](../content/kactl.tex) (the preprocessor reads that list; do not duplicate it elsewhere):

contest, math, data-structures, numerical, number-theory, combinatorial, graph, strings, geometry, various, then appendix (on a new `multicols*` block) and the alphabetical index.

The PDF indexes included snippet filenames and numbered topic headings automatically. `make kactl` and `make web-pdf` run two LaTeX passes to resolve the TOC, then `makeindex` and a final LaTeX pass to print the sorted entries with linked page numbers.

Team name, members, university, and contest line are also in `content/kactl.tex`. Do not put those in the README or web HTML as a second source of truth.

`content/tex/` and `content/test-session/` are not snippet chapters.

## Including a snippet

`\kactlimport{File.h}` in that chapter’s `chapter.tex`. Preprocess writes `build/listings/<chapter>/File.h.tex`; `\kactlimport` `\input`s that file. Language is inferred from the filename (`.h` → C++ with header comments; `template.cpp`, `.vimrc`, `hash.sh`, … are treated as raw listings).

Comment the `\kactlimport` line (`% \kactlimport{UnionFind.h}`) to drop the snippet from the PDF. Preprocess still lists it, with `includedInPdf: false`. The site hides those by default and has a toggle to show them.

`make showexcluded` lists `content/**/*.h` (and `.py`/`.java`) that have no `\kactlimport` at all.

## Header block

C++/Java/Python snippets start with a `/** ... */` (or `'''` / `"""`) metadata comment. The preprocessor requires **Author** and **Description**. Known keys:

`Author`, `Date`, `Description`, `Source`, `Time`, `Memory`, `License`, `Status`, `Usage`, `Details`

Unknown keys are a PDF build error (`\kactlerror`). Description/Usage/Time appear above the listing; `#include`s become the left caption; a 6-char hash and line count become the right caption.

Geometry snippets with a figure use the same glued minipages as upstream KACTL: text in `\begin{minipage}{\dimexpr\linewidth-15mm\relax}` (upstream hard-codes `75mm`) next to a 15mm figure, plus the per-figure `\vspace{-Nmm}` on short descriptions. Do not wrap that in an `\hfill` hbox — the extra gap is what made the diagrams look sparse.

Prefer `Status: stress-tested` when there is a matching file under `stress-tests/`.

## What the preprocessor strips

Implemented once in [tools/kactl/snippet.py](../tools/kactl/snippet.py). Before hashing and typesetting:

- Lines containing `exclude-line` are dropped.
- `include-line` uncomments a `// ` prefix so a line can live commented in the source but print in the PDF.
- `///` to end-of-line is stripped (and a now-empty line is dropped).
- `#pragma once` is dropped.
- `#include ...` is dropped from the listing **unless** the line also contains `keep-include` (needed for `<bits/extc++.h>`, `immintrin.h`, etc.). Those includes are still recorded as dependencies.

The 6-char hash is `content/contest/hash.sh`: `cpp -dD -P -fpreprocessed`, strip whitespace, MD5, first 6 chars. Same idea as `:Hash` in `content/contest/.vimrc`.

## Style

- Line width **63 characters**, **tabs** for indentation (tab = 2 spaces in the PDF). listings `basewidth` is `0.5em` (Inconsolata); do not restore the Courier `0.6em` default or long lines wrap.
- For range APIs, state the interval using the actual parameter names in `Description`, and say which endpoints are included/excluded. Document index bounds, value bounds, and callback bounds separately when they differ; path queries should say whether endpoint vertices are included. Do not assume a notebook-wide range convention.
- Terse contest macros from [content/contest/template.cpp](../content/contest/template.cpp): `rep`, `all`, `sz`, `pb`, `fr`, `sc`, `ll`, `pii`, `vi`. This fork’s template uses `pb` / `fr` / `sc` and does **not** use `cin.exceptions`.
- Do not make APIs overly generic; the code is typed by hand in contest.
- Recursive pointer structs: use a short name (`Node`, or `BinaryTrie` at the call site) and `using T = ...` for self-references. Do not invent `PersistNode`-style names to dodge test clashes — wrap colliding `#include`s in namespaces instead.

## Adding a snippet

1. Put the file in the right `content/<chapter>/` directory.
2. Add a header block (Author + Description at minimum).
3. Add `\kactlimport{YourFile.h}` in that chapter’s `chapter.tex` (or leave it commented if it should stay out of the PDF).
4. Add a stress test under `stress-tests/<chapter>/` when the algorithm is non-trivial (see [verify.md](verify.md)).
5. If it is a local addition or replacement of upstream, update [fork.md](fork.md).
6. Rebuild: `make kactl` or `make web-pdf` for the PDF (both run preprocess). The snippets site picks it up after `make preprocess` (or `npm run dev` / `npm run build`, whose `predev`/`prebuild` call that same Make target).

## Bug review scope

User clarification from the 2026-10-09 snippet review:

- Look for algorithmic and implementation bugs on valid, non-degenerate inputs within the snippet's assumptions.
- Treat a defined `inf` / `INF` sentinel as a stated bound.
- Assume intermediate arithmetic fits the chosen types. Overflow alone is not a review finding, even if every input and the final answer fit. Callers choose suitable types and bounds.
- Geometry callers should keep points near the origin relative to the size of the geometry, translating to a common local origin when needed. Large-translation floating-point cancellation is an accepted limitation; warn about it rather than automatically hardening every snippet.

Accordingly, the review's overflow findings in `WeightedMatching.h`, `ModSum.h`, `TernarySearch.h`, and `ConstantIntervals.h` are outside the desired scope. Translation-related failures in `DelaunayTriangulation.h` and `PolyhedronVolume.h` are covered by the geometry warning, not queued for algorithm changes.

### Dismissed findings and accepted limits

Further user decisions from the 2026-10-09 review. Apply these in future reviews; do not reopen them without new evidence of a failure within the accepted assumptions.

- **Fenwick tree size:** the user accepts a fixed binary-lifting bound. At their request, `FenwickTree.h` now starts at `1<<29` and documents `n < 2^30`. An array of `1<<25` long longs already uses 256 MiB; `1<<30` would use 8 GiB. Do not propose a dynamic starting power merely to support larger trees. The original failure near `2^26` is fixed by the increased bound.
- **C++ Euclid negative inputs:** the user chose a documented restriction rather than support for negative inputs. `euclid.h` says exactly "Requires positive inputs." Negative-input failures are outside that contract. Use plain English; the user explicitly rejected "normalize negative residues" as wording.
- **Java Euclid:** the user does not use it and chose exclusion from the PDF rather than an algorithm fix. Its import in `content/number-theory/chapter.tex` was already commented out. Keep it excluded; the negative-input bug remains in the unused source and is not queued for repair.
- **Overflow, sentinel bounds, and translated geometry:** retain the exclusions above. These are accepted caller responsibilities, not unfinished fixes.

The half-plane parallel-detection and BumpAllocator/SmallPtr null-offset findings were **accepted and fixed**, not dismissed. `HalfplaneIntersection.h` uses raw directions and compensated determinants; `BumpAllocator.h` asserts that the aligned offset is nonzero and documents reserved capacity. Regression tests cover both.

### Allocator review fixes

The two reproduced issues in `content/various/BumpAllocatorSTL.h` are fixed:

- Allocator instances compare equal across rebound types, supporting `list::splice`, `list::merge`, and checked container swaps. C++20 derives `!=` from `==`.
- Allocation aligns the absolute address, supporting over-aligned elements even when the arena base has only 16-byte alignment.

Regression coverage lives in `stress-tests/various/BumpAllocatorSTL.cpp`. Arena capacity, including alignment padding, remains the caller's responsibility; deallocation does not reclaim space.
