"""Optional post-build check for missing or substituted listing characters.

Run python3 -m tools.kactl.check_pdf after make web-pdf. Requires pypdf.
"""

from __future__ import annotations

import json
from pathlib import Path

from . import REPO_ROOT, WEB_PUBLIC


def compact(text: str) -> str:
    # PDF whitespace varies with indentation, wrapping and column breaks.
    return "".join(text.split())


def listing_text(pdf: Path) -> str:
    from pypdf import PdfReader

    parts: list[str] = []

    def collect(text, cm, tm, font, size):
        # Restrict extraction to the listing font, excluding the index and
        # running heads. Captions can use this font too, so allow gaps.
        if font and "Inconsolata" in font.get("/BaseFont", "") and 6 < size < 8:
            parts.append(text)

    for page in PdfReader(pdf).pages:
        page.extract_text(visitor_text=collect)
    return compact("".join(parts))


def main() -> None:
    payload = json.loads((WEB_PUBLIC / "snippets.json").read_text(encoding="utf-8"))
    source = {s["id"]: compact(s["code"]) for s in payload["snippets"]}
    text = listing_text(REPO_ROOT / "kactl.pdf")
    position = 0
    missing = []
    checked = 0
    for block in payload["document"]:
        if block["type"] != "snippet" or not block["includedInPdf"]:
            continue
        code = source[block["id"]]
        if not code:
            continue
        checked += 1
        start = text.find(code, position)
        if start == -1:
            missing.append(block["id"])
        else:
            position = start + len(code)
    if missing:
        raise SystemExit("PDF text differs from source in " + ", ".join(missing))
    print(f"All {checked} PDF listings match the source ignoring whitespace.")


if __name__ == "__main__":
    main()
