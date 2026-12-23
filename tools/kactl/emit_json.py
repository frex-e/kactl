"""Project notebook blocks into the site's ordered document and snippet lookup."""

from __future__ import annotations

import json
from pathlib import Path

from . import WEB_PUBLIC
from .model import Document, Heading, Prose, Snippet
from .richtext import Break, Items, RichText, Span, Style, Table, plain_text


def rich_json(nodes: RichText) -> list:
    """Keep whitespace between inline elements, dropping it around blocks."""
    result = []
    pending = None
    inline = False
    for node in nodes:
        if isinstance(node, Break) or (isinstance(node, str) and not node.strip()):
            if inline and (pending is None or isinstance(node, Break)):
                pending = {"kind": node.kind} if isinstance(node, Break) else " "
            continue
        inline = not (isinstance(node, (Items, Table)) or
                      isinstance(node, Span) and node.kind == "display")
        if pending and inline:
            result.append(pending)
        pending = None
        if isinstance(node, str):
            result.append(node)
        elif isinstance(node, Span):
            if node.kind == "complexity":
                result.append({"kind": "math", "text": f"O({node.text})"})
            else:
                result.append({"kind": node.kind, "text": node.text})
        elif isinstance(node, Style):
            result.append({"kind": node.kind, "children": rich_json(node.children)})
        elif isinstance(node, Items):
            result.append({"kind": "list", "items": [rich_json(i) for i in node.items]})
        elif isinstance(node, Table):
            rows = [[rich_json(c) for c in row] for row in node.rows]
            result.append({"kind": "table", "rows": rows})
    return result


def snippet_json(snippet: Snippet, chapter: str) -> dict:
    source = snippet.source
    meta = source.metadata
    return {
        "id": snippet.id,
        "name": source.path.name,
        "chapter": chapter,
        "language": source.language.syntax_lang,
        **({"figure": meta.figure} if meta.figure else {}),
        "description": rich_json(meta.description),
        "searchText": plain_text(meta.description),
        "usage": meta.usage,
        "time": rich_json(meta.time),
        "memory": rich_json(meta.memory),
        "status": meta.status,
        "author": meta.author,
        "source": meta.source,
        "dependencies": list(snippet.dependencies),
        "includedInPdf": snippet.included_in_pdf,
        "code": source.code,
    }


def document_payload(document: Document) -> dict:
    blocks = []
    snippets = []
    for chapter in document.chapters:
        records = []
        for block in chapter.blocks:
            entry = {"id": block.id, "chapter": chapter.id}
            if isinstance(block, Heading):
                entry.update(type="heading", title=block.title, level=block.level, searchText=block.title)
            elif isinstance(block, Prose):
                entry.update(type="prose", content=rich_json(block.content), searchText=plain_text(block.content))
                if block.figure:
                    entry["figure"] = block.figure
            else:
                records.append(snippet_json(block, chapter.id))
                entry.update(type="snippet", includedInPdf=block.included_in_pdf)
            blocks.append(entry)
        snippets.extend(sorted(records, key=lambda s: s["name"].lower()))
    return {
        "chapters": [{"id": c.id, "title": c.title} for c in document.chapters],
        "snippets": snippets,
        "document": blocks,
    }


def write_snippets_json(document: Document, out: Path = WEB_PUBLIC / "snippets.json") -> None:
    data = json.dumps(document_payload(document), ensure_ascii=False, separators=(",", ":"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(data + "\n", encoding="utf-8")
