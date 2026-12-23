"""Build notebook artifacts or check the source without writing them."""

from __future__ import annotations

import argparse
import sys

from . import CONTENT
from .chapter import Import, chapter_order, parse_chapter
from .emit_json import write_snippets_json
from .emit_tex import write_pdf_artifacts
from .pipeline import build_document


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cmd", nargs="?", default="preprocess",
                        choices=["preprocess", "check", "web", "showexcluded"])
    args = parser.parse_args()
    try:
        if args.cmd == "showexcluded":
            for chapter in chapter_order():
                for entry in parse_chapter(CONTENT / chapter / "chapter.tex"):
                    if isinstance(entry, Import) and not entry.line:
                        print(f"content/{chapter}/{entry.name}")
            return 0
        document = build_document()
        if args.cmd == "preprocess":
            write_pdf_artifacts(document)
        if args.cmd != "check":
            write_snippets_json(document)
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    count = sum(1 for _ in document.snippets())
    print(f"Checked {count} snippets in {len(document.chapters)} chapters.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
