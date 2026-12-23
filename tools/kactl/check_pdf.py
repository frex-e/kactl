"""Check the finished PDF against the web index. Run after make web-pdf with pypdf."""

from __future__ import annotations

import json
from typing import Iterator

from . import BUILD, WEB_PUBLIC


def compact(text: str) -> str:
    # PDF whitespace varies with indentation, wrapping and column breaks.
    return "".join(text.split())


def inline_code(nodes: list) -> Iterator[str]:
    for node in nodes:
        if isinstance(node, str):
            continue
        if node["kind"] == "code":
            yield node["text"]
        elif "children" in node:
            yield from inline_code(node["children"])


def examples(record: dict) -> Iterator[tuple[str, str]]:
    """All monospaced literals in the order in which the PDF typesets them."""
    for field in ("description", "usage", "memory", "time", "code"):
        value = record[field]
        if isinstance(value, str):
            if value:
                yield field, value
        else:
            for text in inline_code(value):
                yield field, text


def main() -> None:
    from pypdf import PdfReader

    payload = json.loads((WEB_PUBLIC / "snippets.json").read_text(encoding="utf-8"))
    records = {s["id"]: s for s in payload["snippets"]}
    pdf = PdfReader(BUILD / "latex/kactl.pdf")
    parts: list[str] = []
    errors = []

    def collect(text, cm, tm, font, size):
        # Footnotesize Inconsolata includes literal examples and source, but
        # excludes the index, running heads and tiny dependency captions.
        if font and "Inconsolata" in font.get("/BaseFont", "") and 6 < size < 8:
            parts.append(text)

    destinations = pdf.named_destinations
    contents_targets = set()
    index_pages = set()
    links = 0
    for i, page in enumerate(pdf.pages):
        page.extract_text(visitor_text=collect)
        for ref in page.get("/Annots", []):
            action = ref.get_object().get("/A")
            if action and action.get("/S") == "/GoTo":
                name = action["/D"]
                links += 1
                dest = destinations.get(name)
                target = pdf.get_destination_page_number(dest) if dest else None
                if target is None or target < 0:
                    errors.append(f"page {i}: broken link to {name}")
                elif name.startswith("page."):
                    index_pages.add(i)
                else:
                    contents_targets.add(target)

    # MakeIndex emits page links. The contents should point to the first
    # such page, including on a build that started without an .ind file.
    if not index_pages or min(index_pages) not in contents_targets:
        errors.append("missing alphabetical index or contents link")

    text = compact("".join(parts))
    position = checked = 0
    for block in payload["document"]:
        if block["type"] != "snippet" or not block["includedInPdf"]:
            continue
        for field, literal in examples(records[block["id"]]):
            needle = compact(literal)
            start = text.find(needle, position)
            if start == -1:
                errors.append(f"{block['id']}: {field} differs from source ({literal[:40]!r})")
            else:
                position = start + len(needle)
                checked += 1

    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked {checked} code fragments ignoring whitespace and {links} internal links.")


if __name__ == "__main__":
    main()
